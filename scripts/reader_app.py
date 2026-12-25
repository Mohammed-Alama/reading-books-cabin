from __future__ import annotations

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sys
from typing import Any, Callable
import urllib.parse
import webbrowser

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.reader_store import InvalidIdentifierError, ReaderStore
from scripts.schemas import SchemaError

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".csv": "text/csv; charset=utf-8",
    ".apkg": "application/octet-stream",
    ".mp3": "audio/mpeg",
}

RANGE_RE = re.compile(r"^bytes=(\d*)-(\d*)$")


class CabinReaderServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(
        self,
        server_address: tuple[str, int],
        handler_class: type[BaseHTTPRequestHandler],
        store: ReaderStore,
        reader_dir: Path,
        docs_dir: Path,
        quiet: bool = False,
    ) -> None:
        self.store = store
        self.reader_dir = reader_dir.resolve()
        self.docs_dir = docs_dir.resolve()
        self.quiet = quiet
        super().__init__(server_address, handler_class)


class ReaderRequestHandler(BaseHTTPRequestHandler):
    server: CabinReaderServer

    def log_message(self, format: str, *args: Any) -> None:
        if not self.server.quiet:
            super().log_message(format, *args)

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object")
        return data

    def _serve_file_from(self, base_dir: Path, rel_path: str) -> None:
        target = (base_dir / rel_path).resolve()
        if not target.is_relative_to(base_dir) or not target.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Asset not found"})
            return
        data = target.read_bytes()
        ctype = CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _serve_static(self, rel_name: str) -> None:
        self._serve_file_from(self.server.reader_dir, rel_name)

    def _serve_site(self, rel_segments: list[str]) -> None:
        if any(seg in ("", ".", "..") or "/" in seg or "\\" in seg for seg in rel_segments):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid site path"})
            return
        rel = "/".join(rel_segments) if rel_segments else "index.html"
        self._serve_file_from(self.server.docs_dir, rel)

    def _serve_pdf(self, slug: str) -> None:
        pdf_path = self.server.store.get_pdf_path(slug)
        total_size = pdf_path.stat().st_size
        range_header = self.headers.get("Range")

        if range_header:
            match = RANGE_RE.match(range_header.strip())
            if not match:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{total_size}")
                self.end_headers()
                return
            start_str, end_str = match.groups()
            if start_str == "" and end_str == "":
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.end_headers()
                return
            if start_str == "":
                suffix = int(end_str)
                start = max(0, total_size - suffix)
                end = total_size - 1
            else:
                start = int(start_str)
                end = int(end_str) if end_str else total_size - 1
            if start >= total_size or end < start:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{total_size}")
                self.end_headers()
                return
            end = min(end, total_size - 1)
            chunk_len = end - start + 1

            self.send_response(HTTPStatus.PARTIAL_CONTENT)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{total_size}")
            self.send_header("Content-Length", str(chunk_len))
            self.end_headers()
            if self.command != "HEAD":
                with pdf_path.open("rb") as fh:
                    fh.seek(start)
                    remaining = chunk_len
                    while remaining > 0:
                        buf = fh.read(min(65536, remaining))
                        if not buf:
                            break
                        self.wfile.write(buf)
                        remaining -= len(buf)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/pdf")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(total_size))
        self.end_headers()
        if self.command != "HEAD":
            with pdf_path.open("rb") as fh:
                while True:
                    buf = fh.read(65536)
                    if not buf:
                        break
                    self.wfile.write(buf)

    def _dispatch(self, method: str) -> None:
        parsed = urllib.parse.urlsplit(self.path)
        raw_segments = [urllib.parse.unquote(seg) for seg in parsed.path.split("/") if seg]
        query = urllib.parse.parse_qs(parsed.query)

        try:
            # Static assets
            if method in ("GET", "HEAD") and parsed.path in ("/", "/index.html"):
                self._serve_static("index.html")
                return
            if method in ("GET", "HEAD") and len(raw_segments) == 2 and raw_segments[0] == "assets":
                self._serve_static(raw_segments[1])
                return
            if method in ("GET", "HEAD") and len(raw_segments) >= 1 and raw_segments[0] == "site":
                self._serve_site(raw_segments[1:])
                return

            # API routes
            if method == "GET" and raw_segments == ["api", "tracks"]:
                self._send_json(HTTPStatus.OK, self.server.store.list_tracks())
                return

            if method in ("GET", "HEAD") and len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "pdf":
                self._serve_pdf(raw_segments[2])
                return

            if method == "GET" and len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "cards":
                self._send_json(HTTPStatus.OK, self.server.store.get_cards(raw_segments[2]))
                return

            if method == "GET" and len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "glossary":
                self._send_json(HTTPStatus.OK, self.server.store.get_glossary(raw_segments[2]))
                return

            if method == "GET" and len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "captures":
                self._send_json(HTTPStatus.OK, self.server.store.get_all_captures(raw_segments[2]))
                return

            if method == "POST" and len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "bookmark":
                body = self._read_json_body()
                bm = self.server.store.save_bookmark(
                    slug=raw_segments[2],
                    page=body.get("page"),
                    chapter=body.get("chapter"),
                    scroll_ratio=body.get("scrollRatio"),
                    snippet=body.get("snippet", ""),
                    session_id=body.get("sessionId", ""),
                    next_reader=body.get("nextReader", ""),
                )
                self._send_json(HTTPStatus.OK, {"bookmark": bm})
                return

            if len(raw_segments) == 4 and raw_segments[:2] == ["api", "tracks"] and raw_segments[3] == "hints":
                slug = raw_segments[2]
                if method == "GET":
                    self._send_json(HTTPStatus.OK, self.server.store.get_hints(slug))
                    return
                if method == "POST":
                    body = self._read_json_body()
                    item = self.server.store.add_hint(
                        slug=slug,
                        page=body.get("page"),
                        kind=body.get("kind", "stop"),
                        title=body.get("title", ""),
                        body=body.get("body", ""),
                        y=body.get("y"),
                    )
                    self._send_json(HTTPStatus.CREATED, {"hint": item})
                    return

            if (
                method == "DELETE"
                and len(raw_segments) == 5
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "hints"
            ):
                removed = self.server.store.delete_hint(raw_segments[2], raw_segments[4])
                if not removed:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Hint not found"})
                    return
                self._send_json(HTTPStatus.OK, {"deleted": True, "id": raw_segments[4]})
                return

            if (
                len(raw_segments) == 6
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "captures"
            ):
                slug, session_id = raw_segments[2], raw_segments[4]
                if method == "GET":
                    self._send_json(HTTPStatus.OK, self.server.store.get_captures(slug, session_id))
                    return
                if method == "POST":
                    body = self._read_json_body()
                    item = self.server.store.upsert_capture(
                        slug=slug,
                        session_id=session_id,
                        term=body.get("term", ""),
                        page=body.get("page"),
                        context_sentence=body.get("contextSentence", ""),
                        note=body.get("note", ""),
                        rects=body.get("rects"),
                        ipa=body.get("ipa"),
                        part_of_speech=body.get("partOfSpeech"),
                        meaning=body.get("meaning"),
                        tech_meaning=body.get("techMeaning"),
                        arabic_hint=body.get("arabicHint"),
                        syllables=body.get("syllables"),
                        lookup_source=body.get("lookupSource"),
                    )
                    self._send_json(HTTPStatus.CREATED, {"capture": item})
                    return

            if (
                len(raw_segments) == 6
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "notes"
            ):
                slug, session_id = raw_segments[2], raw_segments[4]
                if method == "GET":
                    self._send_json(HTTPStatus.OK, self.server.store.get_notes(slug, session_id))
                    return
                if method == "POST":
                    body = self._read_json_body()
                    item = self.server.store.add_note(
                        slug,
                        session_id,
                        kind=body.get("kind", "question"),
                        text=body.get("text", ""),
                        page=body.get("page", 1),
                        chapter=body.get("chapter"),
                    )
                    self._send_json(HTTPStatus.CREATED, {"note": item})
                    return

            if (
                len(raw_segments) == 7
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "notes"
            ):
                slug, session_id, nid = raw_segments[2], raw_segments[4], raw_segments[6]
                if method == "PATCH":
                    body = self._read_json_body()
                    updated = self.server.store.patch_note(
                        slug,
                        session_id,
                        nid,
                        text=body.get("text"),
                        resolved=body.get("resolved"),
                        kind=body.get("kind"),
                    )
                    self._send_json(HTTPStatus.OK, {"note": updated})
                    return
                if method == "DELETE":
                    removed = self.server.store.delete_note(slug, session_id, nid)
                    if not removed:
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Note not found"})
                        return
                    self._send_json(HTTPStatus.OK, {"deleted": True, "id": nid})
                    return

            if (
                method == "POST"
                and len(raw_segments) == 6
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "wrap-up"
            ):
                slug, session_id = raw_segments[2], raw_segments[4]
                body = self._read_json_body()
                result = self.server.store.wrap_up_session(
                    slug,
                    session_id,
                    chapter=body.get("chapter"),
                    stop_page=body.get("stopPage"),
                    scroll_ratio=body.get("scrollRatio"),
                    stop_snippet=body.get("stopSnippet", ""),
                    next_reader=body.get("nextReader", ""),
                    readers=body.get("readers"),
                    pages_covered=body.get("pagesCovered", ""),
                    include_cards=bool(body.get("includeCards", True)),
                    include_cloze=bool(body.get("includeCloze", True)),
                    rebuild_site=bool(body.get("rebuildSite", True)),
                )
                self._send_json(HTTPStatus.OK, result)
                return

            if (
                method in ("GET", "HEAD")
                and len(raw_segments) == 8
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "captures"
                and raw_segments[7] == "card.png"
            ):
                slug, session_id, cid = raw_segments[2], raw_segments[4], raw_segments[6]
                png_bytes, fname = self.server.store.render_capture_card_png(slug, session_id, cid)
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
                self.send_header("Content-Length", str(len(png_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(png_bytes)
                return

            if (
                method in ("GET", "HEAD")
                and len(raw_segments) == 6
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] in ("export.csv", "export.pdf")
            ):
                slug, session_id = raw_segments[2], raw_segments[4]
                fmt = "csv" if raw_segments[5].endswith(".csv") else "pdf"
                include_cards = (query.get("includeCards") or ["0"])[0].lower() in ("1", "true", "yes")
                include_cloze = (query.get("includeCloze") or ["0"])[0].lower() in ("1", "true", "yes")
                ch_raw = (query.get("chapter") or [""])[0].strip()
                chapter = int(ch_raw) if ch_raw.isdigit() else None
                readers_param = query.get("readers")
                readers = [r.strip() for part in readers_param for r in part.split(",") if r.strip()] if readers_param is not None else None
                data, ctype, filename = self.server.store.export_words(
                    slug,
                    fmt=fmt,
                    session_id=session_id,
                    include_cards=include_cards,
                    include_cloze=include_cloze,
                    chapter=chapter,
                    readers=readers,
                )
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)
                return

            if (
                method in ("GET", "HEAD")
                and len(raw_segments) == 4
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] in ("export-words.csv", "export-words.pdf")
            ):
                slug = raw_segments[2]
                fmt = "csv" if raw_segments[3].endswith(".csv") else "pdf"
                include_cards = (query.get("includeCards") or ["0"])[0].lower() in ("1", "true", "yes")
                include_cloze = (query.get("includeCloze") or ["0"])[0].lower() in ("1", "true", "yes")
                ch_raw = (query.get("chapter") or [""])[0].strip()
                chapter = int(ch_raw) if ch_raw.isdigit() else None
                readers_param = query.get("readers")
                readers = [r.strip() for part in readers_param for r in part.split(",") if r.strip()] if readers_param is not None else None
                data, ctype, filename = self.server.store.export_words(
                    slug,
                    fmt=fmt,
                    session_id=None,
                    include_cards=include_cards,
                    include_cloze=include_cloze,
                    chapter=chapter,
                    readers=readers,
                )
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)
                return

            if (
                len(raw_segments) == 7
                and raw_segments[:2] == ["api", "tracks"]
                and raw_segments[3] == "sessions"
                and raw_segments[5] == "captures"
            ):
                slug, session_id, cid = raw_segments[2], raw_segments[4], raw_segments[6]
                if method == "PATCH":
                    body = self._read_json_body()
                    updated = self.server.store.patch_capture(
                        slug=slug,
                        session_id=session_id,
                        capture_id=cid,
                        note=body.get("note"),
                        status=body.get("status"),
                        ipa=body.get("ipa"),
                        part_of_speech=body.get("partOfSpeech"),
                        meaning=body.get("meaning"),
                        tech_meaning=body.get("techMeaning"),
                        arabic_hint=body.get("arabicHint"),
                        syllables=body.get("syllables"),
                        lookup_source=body.get("lookupSource"),
                    )
                    self._send_json(HTTPStatus.OK, {"capture": updated})
                    return
                if method == "DELETE":
                    removed = self.server.store.delete_capture(slug, session_id, cid)
                    if not removed:
                        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Capture not found"})
                        return
                    self._send_json(HTTPStatus.OK, {"deleted": True, "id": cid})
                    return

            if method == "POST" and raw_segments == ["api", "state"]:
                body = self._read_json_body()
                saved = self.server.store.save_state(body)
                self._send_json(HTTPStatus.OK, {"state": saved})
                return

            if method == "GET" and raw_segments == ["api", "lookup"]:
                slug = (query.get("book") or [""])[0]
                word = (query.get("word") or [""])[0]
                self._send_json(HTTPStatus.OK, self.server.store.lookup_word(slug, word))
                return

            if method in ("GET", "HEAD") and raw_segments == ["api", "tts"]:
                word = (query.get("word") or [""])[0]
                lang = (query.get("lang") or ["en"])[0]
                try:
                    audio = self.server.store.get_tts_audio(word, lang=lang)
                except ValueError as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                except Exception as exc:
                    self._send_json(HTTPStatus.BAD_GATEWAY, {"error": f"Google TTS unavailable: {exc}"})
                    return
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Content-Length", str(len(audio)))
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(audio)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": f"Unknown route: {parsed.path}"})
        except (InvalidIdentifierError, SchemaError, ValueError, json.JSONDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except FileNotFoundError as exc:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
        except BrokenPipeError:
            pass

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_HEAD(self) -> None:
        self._dispatch("HEAD")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")


def create_server(
    repo_root: Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    reader_dir: Path | None = None,
    docs_dir: Path | None = None,
    dictionary_fetcher: Callable[[str], dict[str, str] | None] | None = None,
    tts_fetcher: Callable[[str, str], bytes] | None = None,
    arabic_fetcher: Callable[[str], str] | None = None,
    quiet: bool = False,
) -> CabinReaderServer:
    root = repo_root.resolve()
    assets_dir = (reader_dir or (root / "reader")).resolve()
    site_dir = (docs_dir or (root / "docs")).resolve()
    store = ReaderStore(
        root,
        dictionary_fetcher=dictionary_fetcher,
        tts_fetcher=tts_fetcher,
        arabic_fetcher=arabic_fetcher,
    )
    return CabinReaderServer(
        (host, port),
        ReaderRequestHandler,
        store=store,
        reader_dir=assets_dir,
        docs_dir=site_dir,
        quiet=quiet,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Launch the Cabin OS Live PDF Reading & Word-Capture App.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root path")
    parser.add_argument("--port", type=int, default=8765, help="Localhost port (default: 8765)")
    parser.add_argument("--open", action="store_true", help="Open the reader in your default browser")
    parser.add_argument("--quiet", action="store_true", help="Suppress HTTP access logs")
    args = parser.parse_args()

    try:
        server = create_server(args.root, host="127.0.0.1", port=args.port, quiet=args.quiet)
    except OSError as exc:
        if getattr(exc, "errno", None) in (48, 98):  # EADDRINUSE (macOS=48, Linux=98)
            url = f"http://127.0.0.1:{args.port}"
            if args.open:
                print(f"Port {args.port} is already in use — opening {url} (or pass --port <N> for another instance).")
                webbrowser.open(url)
                return 0
            print(f"Error: Port {args.port} is already in use. Stop the existing server or pass --port <N>.", file=sys.stderr)
            return 1
        raise
    url = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"Cabin Live Reader running at {url} (Ctrl+C to stop)")
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Cabin Live Reader.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
