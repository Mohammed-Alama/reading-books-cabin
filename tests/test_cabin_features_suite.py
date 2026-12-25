from __future__ import annotations

import json
from pathlib import Path
import shutil
import threading
import urllib.request

import pymupdf
import yaml

from scripts.build_site import build_site
from scripts.export_words import build_cloze_items, export_captures_pdf
from scripts.pronunciation import get_pronunciation
from scripts.reader_app import create_server
from scripts.schemas import load_json, load_yaml, validate_repo
from scripts.word_card_png import render_word_card_png


def test_mandatory_pronunciation_never_empty_for_words_compounds_and_phrases():
    samples = [
        "understandable",
        "develop",
        "orthogonality",
        "reversibility",
        "transaction-oriented",
        "declaratively",
        "idempotency",
        "microservices",
        "tracer bullet",
        "xyzcoinedterm",
    ]
    for word in samples:
        res = get_pronunciation(word)
        assert res["ipa"].startswith("/") and res["ipa"].endswith("/") and len(res["ipa"]) > 2, f"Missing IPA for {word}"
        assert res["syllables"].strip(), f"Missing syllables for {word}"


def _build_temp_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "cabin").mkdir(parents=True)
    (repo / "books").mkdir(parents=True)
    track = repo / "tracks" / "demo-book"
    (track / "vocab").mkdir(parents=True)
    (track / "decks").mkdir(parents=True)
    (track / "sessions").mkdir(parents=True)
    (repo / "docs").mkdir(parents=True)

    # Copy real templates and reader assets so full end-to-end build & server work offline
    real_root = Path(__file__).resolve().parent.parent
    shutil.copytree(real_root / "templates", repo / "templates")
    shutil.copytree(real_root / "reader", repo / "reader")

    # Minimal 2-page PDF
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((72, 72), "Orthogonality makes systems easier to change and test.")
    p2 = doc.new_page()
    p2.insert_text((72, 72), "Keep critical architectural decisions reversible when coupling is low.")
    doc.save(repo / "books" / "demo-book.pdf")
    doc.close()

    (repo / "cabin" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "cabin": {
                    "name": "Reading Tech Books",
                    "platform": "HiredCamp",
                    "chatUrl": "https://example.com/chat",
                    "defaultSchedule": "Sun-Thu 4 PM",
                    "siteBaseUrl": "https://mohammed-alama.github.io/reading-books-cabin/",
                },
                "tracks": [{"slug": "demo-book", "status": "active"}],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Engineering Book",
                "subtitle": "Practical Architecture",
                "authors": ["Jane Dev"],
                "localPdf": "books/demo-book.pdf",
                "status": "active",
                "currentChapter": 1,
                "chapters": [
                    {"number": 1, "title": "Foundations", "startPage": 1, "endPage": 1, "status": "in_progress"},
                    {"number": 2, "title": "Flexibility", "startPage": 2, "endPage": 2, "status": "upcoming"},
                ],
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (track / "vocab" / "glossary.json").write_text(
        json.dumps({"book": "demo-book", "entries": []}, indent=2),
        encoding="utf-8",
    )
    (track / "decks" / "cards.json").write_text(
        json.dumps(
            {
                "book": "demo-book",
                "title": "Demo Engineering Book",
                "subtitle": "Practical Architecture",
                "chapters": {"1": "Foundations", "2": "Flexibility"},
                "cards": [
                    {
                        "id": "demo-book:tip:1",
                        "chapter": 1,
                        "cardStyle": "concept",
                        "type": "Design",
                        "tipNumber": 1,
                        "tipName": "Eliminate Effects Between Unrelated Things",
                        "question": "What is orthogonality?",
                        "answer": "Components stay independent so changing one does not break another.",
                        "discussion": "Where is tight coupling hurting your team?",
                        "speakerNote": "",
                        "pdfAnchor": {"page": 1, "sectionTitle": "Topic 1. Orthogonality", "quote": "Orthogonality makes systems easier to change."},
                        "relatedSections": [{"label": "Topic 2. Reversibility", "page": 2, "cardId": "demo-book:tip:2"}],
                    },
                    {
                        "id": "demo-book:tip:2",
                        "chapter": 2,
                        "cardStyle": "concept",
                        "type": "Architecture",
                        "tipNumber": 2,
                        "tipName": "There Are No Final Decisions",
                        "question": "Why keep architecture reversible?",
                        "answer": "Requirements and vendors change; loose coupling preserves options.",
                        "discussion": "Which choice was hardest to reverse?",
                        "speakerNote": "",
                        "pdfAnchor": {"page": 2, "sectionTitle": "Topic 2. Reversibility", "quote": "Keep critical architectural decisions reversible."},
                        "relatedSections": [{"label": "Topic 1. Orthogonality", "page": 1, "cardId": "demo-book:tip:1"}],
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return repo


def _http_json(url: str, method: str = "GET", payload: dict | None = None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def test_cloze_items_and_pdf_worksheet_with_notes():
    captures = [
        {
            "term": "orthogonality",
            "partOfSpeech": "noun",
            "ipa": "/ɔːrˌθɒɡ.əˈnæl.ə.ti/",
            "meaning": "Independence between components.",
            "techMeaning": "Component independence so changes stay localized.",
            "arabicHint": "استقلالية المكونات",
            "contextSentence": "Orthogonality makes systems easier to change and test.",
            "chapter": 1,
            "page": 1,
        }
    ]
    notes = [
        {"id": "n1", "kind": "question", "text": "Does orthogonality apply to DB schemas?", "page": 1, "chapter": 1, "resolved": False},
        {"id": "n2", "kind": "insight", "text": "Adapters isolate third-party SDK churn.", "page": 2, "chapter": 2, "resolved": True},
    ]
    cloze = build_cloze_items(captures)
    assert len(cloze) == 1
    assert "____________" in cloze[0]["blanked"]
    assert "orthogonality" not in cloze[0]["blanked"].lower()

    pdf_bytes = export_captures_pdf(
        captures,
        book_title="Demo Book",
        session_label="01-demo",
        notes=notes,
        include_cloze=True,
    )
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    full_text = "\n".join(p.get_text("text") for p in doc).replace("\xad", "-").replace("\xa0", " ")
    doc.close()
    assert "Fill-in-the-Blank Practice Worksheet" in full_text
    assert "Word Bank" in full_text
    assert "Answer Key" in full_text
    assert "Does orthogonality apply to DB schemas?" in full_text


def test_render_word_card_png_dimensions_and_format():
    png_bytes = render_word_card_png(
        term="reversibility",
        ipa="/rɪˌvɜːr.səˈbɪl.ə.ti/",
        syllables="ri-ver-suh-BIL-i-tee",
        part_of_speech="noun",
        meaning="Ability to undo an architectural decision cleanly.",
        tech_meaning="Designing adapters so vendors can be swapped later.",
        arabic_hint="إمكانية التراجع",
        context_sentence="Keep critical decisions reversible.",
        book_title="The Pragmatic Programmer",
        chapter=2,
        page=105,
    )
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    pix = pymupdf.Pixmap(png_bytes)
    assert pix.width == 1080
    assert pix.height == 1080


def test_end_to_end_bookmark_notes_png_card_and_wrapup_api(tmp_path: Path):
    repo = _build_temp_repo(tmp_path)

    def mock_dict(word: str):
        return {"ipa": f"/{word}/", "partOfSpeech": "noun", "meaning": f"Meaning of {word}", "audioUrl": ""}

    def mock_arabic(_word: str):
        return "معنى عربي"

    server = create_server(
        repo,
        host="127.0.0.1",
        port=0,
        dictionary_fetcher=mock_dict,
        arabic_fetcher=mock_arabic,
        quiet=True,
    )
    port = server.server_address[1]
    base = f"http://127.0.0.1:{port}"
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        # 1. Capture a word
        st, cap_res = _http_json(
            f"{base}/api/tracks/demo-book/sessions/01-chapter-1/captures",
            method="POST",
            payload={"term": "orthogonality", "page": 1, "note": "core principle"},
        )
        assert st == 201
        cid = cap_res["capture"]["id"]

        # 2. Download 1080x1080 Word of the Day PNG card
        with urllib.request.urlopen(f"{base}/api/tracks/demo-book/sessions/01-chapter-1/captures/{cid}/card.png", timeout=10) as resp:
            assert resp.status == 200
            assert resp.headers["Content-Type"] == "image/png"
            png = resp.read()
            assert png[:8] == b"\x89PNG\r\n\x1a\n"

        # 3. Notes (Question Parking Lot & Aha-Moments) CRUD
        st, n_res = _http_json(
            f"{base}/api/tracks/demo-book/sessions/01-chapter-1/notes",
            method="POST",
            payload={"kind": "question", "text": "How do we measure coupling?", "page": 1},
        )
        assert st == 201
        nid = n_res["note"]["id"]

        st, patched = _http_json(
            f"{base}/api/tracks/demo-book/sessions/01-chapter-1/notes/{nid}",
            method="PATCH",
            payload={"resolved": True},
        )
        assert st == 200 and patched["note"]["resolved"] is True

        # 4. Bookmark "Where We Stopped" (public book.yaml stays PII-free!)
        st, bm_res = _http_json(
            f"{base}/api/tracks/demo-book/bookmark",
            method="POST",
            payload={
                "page": 2,
                "scrollRatio": 0.35,
                "snippet": "Keep critical architectural decisions reversible.",
                "sessionId": "01-chapter-1",
                "nextReader": "Private Reader Name",
            },
        )
        assert st == 200
        assert bm_res["bookmark"]["page"] == 2
        book_yaml = load_yaml(repo / "tracks" / "demo-book" / "book.yaml")
        assert book_yaml["currentChapter"] == 2
        assert book_yaml["lastBookmark"]["page"] == 2
        assert "nextReader" not in book_yaml["lastBookmark"]

        # 5. Export Study Pack PDF with Cloze Quiz + Flashcards + Notes
        with urllib.request.urlopen(
            f"{base}/api/tracks/demo-book/sessions/01-chapter-1/export.pdf?includeCards=1&includeCloze=1&readers=Host,Reader+2",
            timeout=10,
        ) as resp:
            assert resp.status == 200
            pdf_data = resp.read()
            assert pdf_data.startswith(b"%PDF")

        # 6. 1-Click Wrap-Up Session Pipeline
        st, wrap = _http_json(
            f"{base}/api/tracks/demo-book/sessions/01-chapter-1/wrap-up",
            method="POST",
            payload={
                "chapter": 1,
                "pagesCovered": "p.1–2",
                "stopPage": 2,
                "scrollRatio": 0.4,
                "readers": ["Host", "Reader 2"],
                "includeCards": True,
                "includeCloze": True,
                "rebuildSite": True,
            },
        )
        assert st == 200
        assert wrap["ok"] is True
        assert wrap["addedToGlossary"] == 1
        assert wrap["ankiExported"] is True
        assert wrap["siteRebuilt"] is True
        assert "orthogonality" in wrap["hiredcampRecap"].lower()
        assert "How do we measure coupling?" in wrap["hiredcampRecap"]
        assert "map.html" in wrap["hiredcampRecap"]
        assert (repo / wrap["recapPath"]).exists()
        assert (repo / wrap["pdfPath"]).exists()
        # Verify private reader names did NOT leak into public recap.md
        recap_txt = (repo / wrap["recapPath"]).read_text(encoding="utf-8")
        assert "Private Reader Name" not in recap_txt

        # 7. Verify Concept Map & Cloze Quiz built into docs/ & whole repo passes schema validation
        assert (repo / "docs" / "tracks" / "demo-book" / "map.html").exists()
        vocab_html = (repo / "docs" / "tracks" / "demo-book" / "vocab.html").read_text(encoding="utf-8")
        assert "clozeQuizSection" in vocab_html
        assert "orthogonality" in vocab_html
        validate_repo(repo)
    finally:
        server.shutdown()
        server.server_close()
