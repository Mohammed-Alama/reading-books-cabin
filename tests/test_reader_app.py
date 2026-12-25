import json
from pathlib import Path
import threading
import urllib.error
import urllib.parse
import urllib.request

import pytest

from scripts.reader_app import create_server
from tests.test_reader_store import _seed_reader_repo


@pytest.fixture()
def live_server(tmp_path: Path):
    repo = _seed_reader_repo(tmp_path)
    reader_dir = tmp_path / "reader"
    reader_dir.mkdir()
    (reader_dir / "index.html").write_text("<!doctype html><html><body>Reader OK</body></html>", encoding="utf-8")
    (reader_dir / "styles.css").write_text("body { margin: 0; }", encoding="utf-8")

    docs_dir = repo / "docs" / "tracks" / "demo-book"
    docs_dir.mkdir(parents=True)
    (docs_dir / "deck.html").write_text("<!doctype html><html><body>Big Deck OK</body></html>", encoding="utf-8")

    def stub_fetcher(_word: str):
        return None

    def stub_tts(_word: str, _lang: str = "en") -> bytes:
        return b"\xff\xf3\x84stub-mp3"

    server = create_server(
        repo_root=repo,
        host="127.0.0.1",
        port=0,
        reader_dir=reader_dir,
        dictionary_fetcher=stub_fetcher,
        tts_fetcher=stub_tts,
    )
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}", repo
    finally:
        server.shutdown()
        server.server_close()


def _request(url: str, method: str = "GET", payload: dict | None = None, headers: dict | None = None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req_headers = dict(headers or {})
    if data is not None:
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status, dict(resp.headers), resp.read()


def test_serves_static_index_tracks_and_range_pdf(live_server):
    base, _ = live_server

    status, headers, body = _request(f"{base}/")
    assert status == 200
    assert b"Reader OK" in body

    status, _, body = _request(f"{base}/api/tracks")
    assert status == 200
    data = json.loads(body)
    assert data["tracks"][0]["slug"] == "demo-book"
    assert data["tracks"][0]["pdfAvailable"] is True

    # Full PDF
    status, headers, pdf_bytes = _request(f"{base}/api/tracks/demo-book/pdf")
    assert status == 200
    assert pdf_bytes.startswith(b"%PDF-")
    assert headers.get("Accept-Ranges") == "bytes"

    # Partial Range PDF
    status, headers, chunk = _request(f"{base}/api/tracks/demo-book/pdf", headers={"Range": "bytes=0-99"})
    assert status == 206
    assert len(chunk) == 100
    assert chunk == pdf_bytes[:100]
    assert headers.get("Content-Range", "").startswith("bytes 0-99/")


def test_capture_crud_lookup_state_and_safety(live_server):
    base, repo = live_server

    # Create capture
    status, _, body = _request(
        f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures",
        method="POST",
        payload={
            "term": "orthogonality",
            "page": 2,
            "note": "first note",
            "rects": [{"x": 0.1, "y": 0.2, "w": 0.15, "h": 0.02}],
        },
    )
    assert status == 201
    created = json.loads(body)["capture"]
    cid = created["id"]
    assert cid == "demo-book:p2:orthogonality"
    assert "Good systems embrace orthogonality" in created["contextSentence"]

    # Read back
    status, _, body = _request(f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures")
    assert status == 200
    assert len(json.loads(body)["captures"]) == 1

    # Patch note
    encoded_id = urllib.parse.quote(cid, safe="")
    status, _, body = _request(
        f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures/{encoded_id}",
        method="PATCH",
        payload={"note": "updated note"},
    )
    assert status == 200
    assert json.loads(body)["capture"]["note"] == "updated note"

    # Lookup local glossary + track glossary endpoint
    status, _, body = _request(f"{base}/api/lookup?book=demo-book&word=agency")
    assert status == 200
    assert json.loads(body)["source"] == "glossary"

    status, _, body = _request(f"{base}/api/tracks/demo-book/glossary")
    assert status == 200
    assert json.loads(body)["entries"][0]["term"] == "agency"

    status, _, body = _request(f"{base}/api/tracks/demo-book/captures")
    assert status == 200
    assert isinstance(json.loads(body)["captures"], list)

    # Save host state
    status, _, body = _request(f"{base}/api/state", method="POST", payload={"book": "demo-book", "page": 2, "pdfTheme": "dark"})
    assert status == 200
    assert (repo / "cabin" / "logs" / "private" / "reader-state.json").exists()

    # Delete capture
    status, _, _ = _request(
        f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures/{encoded_id}",
        method="DELETE",
    )
    assert status == 200
    status, _, body = _request(f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures")
    assert json.loads(body)["captures"] == []

    # Save capture with dictionary info and export session + book PDF/CSV
    status, _, body = _request(
        f"{base}/api/tracks/demo-book/sessions/02-chapter-2/captures",
        method="POST",
        payload={
            "term": "certain",
            "page": 2,
            "ipa": "/ˈsɝtņ/",
            "partOfSpeech": "adjective",
            "meaning": "Sure, positive, not doubting.",
            "arabicHint": "متأكد",
            "note": "saved dictionary fields",
        },
    )
    assert status == 201
    saved_cap = json.loads(body)["capture"]
    assert saved_cap["ipa"] == "/ˈsɝtņ/"
    assert saved_cap["partOfSpeech"] == "adjective"
    assert saved_cap["meaning"] == "Sure, positive, not doubting."

    status, headers, csv_body = _request(f"{base}/api/tracks/demo-book/sessions/02-chapter-2/export.csv?readers=Host,Guest")
    assert status == 200
    assert "text/csv" in headers.get("Content-Type", "")
    assert "attachment;" in headers.get("Content-Disposition", "")
    decoded_csv = csv_body.decode("utf-8-sig")
    assert "Sure, positive, not doubting." in decoded_csv
    assert "Host · Guest" in decoded_csv

    status, headers, pdf_body = _request(f"{base}/api/tracks/demo-book/sessions/02-chapter-2/export.pdf?includeCards=1")
    assert status == 200
    assert headers.get("Content-Type") == "application/pdf"
    assert "study-pack.pdf" in headers.get("Content-Disposition", "")
    assert pdf_body.startswith(b"%PDF-")

    status, _, all_pdf_body = _request(f"{base}/api/tracks/demo-book/export-words.pdf")
    assert status == 200
    assert all_pdf_body.startswith(b"%PDF-")

    # Reject path traversal
    with pytest.raises(urllib.error.HTTPError) as exc:
        _request(f"{base}/api/tracks/..%2Fetc/pdf")
    assert exc.value.code == 400


def test_serves_google_tts_and_attached_full_deck_site(live_server):
    base, _ = live_server

    status, headers, audio = _request(f"{base}/api/tts?word=orthogonality")
    assert status == 200
    assert headers.get("Content-Type") == "audio/mpeg"
    assert audio == b"\xff\xf3\x84stub-mp3"

    status, _, deck_body = _request(f"{base}/site/tracks/demo-book/deck.html")
    assert status == 200
    assert b"Big Deck OK" in deck_body

    with pytest.raises(urllib.error.HTTPError) as exc:
        _request(f"{base}/site/..%2Fcabin/config.yaml")
    assert exc.value.code in (400, 404)


def test_hints_crud_endpoints(live_server):
    base, _ = live_server
    status, _, body = _request(f"{base}/api/tracks/demo-book/hints")
    assert status == 200
    assert json.loads(body)["hints"] == []

    status, _, body = _request(
        f"{base}/api/tracks/demo-book/hints",
        method="POST",
        payload={"page": 2, "kind": "stop", "title": "Teach-Back Stop", "body": "Explain orthogonality."},
    )
    assert status == 201
    hid = json.loads(body)["hint"]["id"]

    status, _, body = _request(f"{base}/api/tracks/demo-book/hints")
    assert len(json.loads(body)["hints"]) == 1

    enc = urllib.parse.quote(hid, safe="")
    status, _, _ = _request(f"{base}/api/tracks/demo-book/hints/{enc}", method="DELETE")
    assert status == 200
    status, _, body = _request(f"{base}/api/tracks/demo-book/hints")
    assert json.loads(body)["hints"] == []


def test_reader_frontend_dom_bindings_are_complete():
    import re

    repo_root = Path(__file__).resolve().parent.parent
    js_text = (repo_root / "reader" / "app.js").read_text(encoding="utf-8")
    html_text = (repo_root / "reader" / "index.html").read_text(encoding="utf-8")

    match = re.search(r"const el = \{([\s\S]*?)\};", js_text)
    assert match, "Could not locate `const el = { ... };` in reader/app.js"
    el_block = match.group(1)

    defined = set(re.findall(r"^\s*(\w+):", el_block, flags=re.MULTILINE))
    used = set(re.findall(r"\bel\.(\w+)\b", js_text))
    assert used - defined == set(), f"Missing keys in reader/app.js `el`: {sorted(used - defined)}"

    dom_ids = re.findall(r"getElementById\('([^']+)'\)", el_block)
    missing_html = [dom_id for dom_id in dom_ids if f'id="{dom_id}"' not in html_text]
    assert missing_html == [], f"Missing DOM IDs in reader/index.html: {missing_html}"
