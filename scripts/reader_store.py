from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import threading
from typing import Any, Callable
import urllib.error
import urllib.parse
import urllib.request

import pymupdf

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.extract_pdf_highlights import _find_surrounding_sentence, _normalize_slug
from scripts.schemas import load_json, load_yaml, validate_captures_json, validate_reading_hints_json

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DICTIONARY_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
GOOGLE_TTS_URL = "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={lang}&q={q}"


def fetch_google_tts(text: str, lang: str = "en", timeout: float = 4.0) -> bytes:
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()[:200]
    if not cleaned:
        raise ValueError("TTS text cannot be empty")
    safe_lang = "en" if not re.match(r"^[a-z]{2}(-[A-Z]{2})?$", lang or "") else lang
    url = GOOGLE_TTS_URL.format(lang=urllib.parse.quote(safe_lang), q=urllib.parse.quote(cleaned))
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Referer": "https://translate.google.com/",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


class InvalidIdentifierError(ValueError):
    """Raised when a track slug or session ID fails strict safety validation."""


def validate_slug(value: str, label: str = "identifier") -> str:
    if not isinstance(value, str) or not SLUG_RE.match(value):
        raise InvalidIdentifierError(f"Invalid {label} {value!r}: expected lowercase kebab-case [a-z0-9-]")
    return value


def fetch_dictionary_api(word: str, timeout: float = 2.0) -> dict[str, str] | None:
    cleaned = word.strip().lower()
    if not cleaned or " " in cleaned:
        return None
    url = DICTIONARY_API_URL.format(word=urllib.parse.quote(cleaned))
    req = urllib.request.Request(url, headers={"User-Agent": "ReadingTechCabinReader/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, list) or not data:
        return None
    entry = data[0]
    ipa = entry.get("phonetic") or ""
    audio_url = ""
    for phon in entry.get("phonetics") or []:
        if not ipa and phon.get("text"):
            ipa = phon["text"]
        if not audio_url and phon.get("audio"):
            audio_url = phon["audio"]
    part_of_speech = ""
    meaning = ""
    for m in entry.get("meanings") or []:
        defs = m.get("definitions") or []
        if defs and defs[0].get("definition"):
            part_of_speech = m.get("partOfSpeech") or ""
            meaning = defs[0]["definition"]
            break
    return {
        "ipa": ipa,
        "partOfSpeech": part_of_speech,
        "meaning": meaning,
        "audioUrl": audio_url,
    }


class ReaderStore:
    """Thread-safe local repository store for the Live PDF Reading & Word-Capture App."""

    def __init__(
        self,
        repo_root: Path,
        dictionary_fetcher: Callable[[str], dict[str, str] | None] | None = None,
        tts_fetcher: Callable[[str, str], bytes] | None = None,
    ) -> None:
        self.repo_root = repo_root.resolve()
        self._lock = threading.Lock()
        self._lookup_cache: dict[str, dict[str, Any]] = {}
        self._tts_cache: dict[tuple[str, str], bytes] = {}
        self._dictionary_fetcher = dictionary_fetcher or fetch_dictionary_api
        self._tts_fetcher = tts_fetcher or fetch_google_tts

    def get_tts_audio(self, text: str, lang: str = "en") -> bytes:
        cleaned = re.sub(r"\s+", " ", (text or "")).strip().lower()[:200]
        if not cleaned:
            raise ValueError("Word for TTS cannot be empty")
        safe_lang = "en" if not re.match(r"^[a-z]{2}(-[A-Z]{2})?$", lang or "") else lang
        key = (safe_lang, cleaned)
        if key in self._tts_cache:
            return self._tts_cache[key]
        audio = self._tts_fetcher(cleaned, safe_lang)
        if not audio:
            raise RuntimeError("Empty TTS response")
        with self._lock:
            if len(self._tts_cache) > 400:
                self._tts_cache.clear()
            self._tts_cache[key] = audio
        return audio

    def _track_dir(self, slug: str) -> Path:
        validate_slug(slug, "track slug")
        track_dir = (self.repo_root / "tracks" / slug).resolve()
        tracks_root = (self.repo_root / "tracks").resolve()
        if not track_dir.is_relative_to(tracks_root):
            raise InvalidIdentifierError(f"Unsafe track path: {slug!r}")
        if not (track_dir / "book.yaml").exists():
            raise FileNotFoundError(f"Track not found: {slug}")
        return track_dir

    def _captures_path(self, slug: str, session_id: str) -> Path:
        validate_slug(session_id, "session id")
        track_dir = self._track_dir(slug)
        sessions_root = (track_dir / "sessions").resolve()
        cap_path = (sessions_root / session_id / "captures.json").resolve()
        if not cap_path.is_relative_to(sessions_root):
            raise InvalidIdentifierError(f"Unsafe session path: {session_id!r}")
        return cap_path

    def _state_path(self) -> Path:
        return self.repo_root / "cabin" / "logs" / "private" / "reader-state.json"

    def load_state(self) -> dict[str, Any]:
        path = self._state_path()
        if not path.exists():
            return {}
        try:
            data = load_json(path)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def save_state(self, state: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(state, dict):
            raise ValueError("State payload must be a JSON object")
        path = self._state_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            current = self.load_state()
            current.update(state)
            path.write_text(json.dumps(current, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return current

    def get_pdf_path(self, slug: str) -> Path:
        track_dir = self._track_dir(slug)
        book = load_yaml(track_dir / "book.yaml")
        rel = (book.get("localPdf") or "").strip()
        if not rel:
            raise FileNotFoundError(f"No localPdf configured in tracks/{slug}/book.yaml")
        pdf_path = (self.repo_root / rel).resolve()
        books_root = (self.repo_root / "books").resolve()
        if not pdf_path.is_relative_to(books_root):
            raise InvalidIdentifierError(f"PDF path must reside inside books/: {rel!r}")
        if not pdf_path.exists():
            raise FileNotFoundError(f"Local PDF not found at {rel}")
        return pdf_path

    def list_tracks(self) -> dict[str, Any]:
        config = load_yaml(self.repo_root / "cabin" / "config.yaml")
        tracks: list[dict[str, Any]] = []
        for entry in config.get("tracks", []):
            slug = entry["slug"]
            track_dir = self._track_dir(slug)
            book = load_yaml(track_dir / "book.yaml")
            pdf_rel = (book.get("localPdf") or "").strip()
            pdf_available = False
            if pdf_rel:
                try:
                    self.get_pdf_path(slug)
                    pdf_available = True
                except (FileNotFoundError, InvalidIdentifierError):
                    pdf_available = False

            sessions_dir = track_dir / "sessions"
            sessions = sorted(p.name for p in sessions_dir.iterdir() if p.is_dir()) if sessions_dir.exists() else []
            tracks.append(
                {
                    "slug": slug,
                    "title": book["title"],
                    "subtitle": book.get("subtitle", ""),
                    "authors": book.get("authors", []),
                    "status": book.get("status", "planned"),
                    "currentChapter": book.get("currentChapter", 1),
                    "localPdf": pdf_rel,
                    "pdfAvailable": pdf_available,
                    "chapters": book.get("chapters", []),
                    "sessions": sessions,
                }
            )
        return {
            "cabin": config.get("cabin", {}),
            "tracks": tracks,
            "state": self.load_state(),
        }

    def get_cards(self, slug: str) -> dict[str, Any]:
        track_dir = self._track_dir(slug)
        cards_path = track_dir / "decks" / "cards.json"
        if not cards_path.exists():
            book = load_yaml(track_dir / "book.yaml")
            return {"book": slug, "title": book["title"], "subtitle": book.get("subtitle", ""), "chapters": {}, "cards": []}
        return load_json(cards_path)

    def get_hints(self, slug: str) -> dict[str, Any]:
        track_dir = self._track_dir(slug)
        hints_path = track_dir / "reading-hints.json"
        if not hints_path.exists():
            return {"book": slug, "hints": []}
        return load_json(hints_path)

    def add_hint(
        self,
        slug: str,
        page: int,
        kind: str,
        title: str,
        body: str = "",
        y: float | None = None,
    ) -> dict[str, Any]:
        track_dir = self._track_dir(slug)
        hints_path = track_dir / "reading-hints.json"
        cleaned_title = re.sub(r"\s+", " ", (title or "")).strip()
        if not cleaned_title:
            raise ValueError("Hint title cannot be empty")
        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            raise ValueError("Page must be a positive integer")
        hid = f"{slug}:{kind}:p{page}:{_normalize_slug(cleaned_title)}"
        item: dict[str, Any] = {
            "id": hid,
            "page": page,
            "kind": kind,
            "title": cleaned_title,
            "body": (body or "").strip(),
        }
        if y is not None:
            item["y"] = max(0.0, min(1.0, round(float(y), 4)))

        with self._lock:
            payload = self.get_hints(slug)
            hints = [h for h in payload.get("hints", []) if h["id"] != hid]
            hints.append(item)
            new_payload = {"book": slug, "hints": hints}
            validate_reading_hints_json(new_payload, str(hints_path))
            hints_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return item

    def delete_hint(self, slug: str, hint_id: str) -> bool:
        track_dir = self._track_dir(slug)
        hints_path = track_dir / "reading-hints.json"
        with self._lock:
            payload = self.get_hints(slug)
            hints = list(payload.get("hints", []))
            remaining = [h for h in hints if h["id"] != hint_id]
            if len(remaining) == len(hints):
                return False
            new_payload = {"book": slug, "hints": remaining}
            validate_reading_hints_json(new_payload, str(hints_path))
            hints_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return True

    def get_captures(self, slug: str, session_id: str) -> dict[str, Any]:
        cap_path = self._captures_path(slug, session_id)
        if not cap_path.exists():
            return {"book": slug, "sessionId": session_id, "captures": []}
        return load_json(cap_path)

    def _infer_chapter(self, book: dict[str, Any], page: int) -> int:
        chapters = book.get("chapters") or []
        for ch in chapters:
            start = ch.get("startPage")
            end = ch.get("endPage")
            if isinstance(start, int) and isinstance(end, int) and start <= page <= end:
                return int(ch["number"])
        best = int(book.get("currentChapter") or 1)
        for ch in chapters:
            start = ch.get("startPage")
            if isinstance(start, int) and start <= page:
                best = int(ch["number"])
        return best

    def _extract_pdf_sentence(self, slug: str, page: int, term: str) -> str:
        try:
            pdf_path = self.get_pdf_path(slug)
        except (FileNotFoundError, InvalidIdentifierError):
            return ""
        doc = pymupdf.open(pdf_path)
        try:
            if page < 1 or page > len(doc):
                return ""
            page_text = doc[page - 1].get_text("text") or ""
            return _find_surrounding_sentence(page_text, term)
        finally:
            doc.close()

    def _sanitize_rects(self, rects: Any) -> list[dict[str, float]] | None:
        if not rects or not isinstance(rects, list):
            return None
        cleaned: list[dict[str, float]] = []
        for r in rects:
            if not isinstance(r, dict):
                continue
            try:
                x = max(0.0, min(1.0, round(float(r["x"]), 4)))
                y = max(0.0, min(1.0, round(float(r["y"]), 4)))
                w = max(0.0, min(1.0, round(float(r["w"]), 4)))
                h = max(0.0, min(1.0, round(float(r["h"]), 4)))
            except (KeyError, TypeError, ValueError):
                continue
            if w > 0 and h > 0:
                cleaned.append({"x": x, "y": y, "w": w, "h": h})
        return cleaned or None

    def upsert_capture(
        self,
        slug: str,
        session_id: str,
        term: str,
        page: int,
        context_sentence: str = "",
        note: str = "",
        rects: list[dict[str, float]] | None = None,
    ) -> dict[str, Any]:
        cleaned_term = re.sub(r"\s+", " ", (term or "")).strip(" \t\r\n.,;:!?\"'()[]{}")
        if not cleaned_term:
            raise ValueError("Captured term cannot be empty")
        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            raise ValueError("Page must be a positive integer")

        track_dir = self._track_dir(slug)
        book = load_yaml(track_dir / "book.yaml")
        cap_path = self._captures_path(slug, session_id)
        cid = f"{slug}:p{page}:{_normalize_slug(cleaned_term)}"

        sentence = self._extract_pdf_sentence(slug, page, cleaned_term) or (context_sentence or "").strip()
        chapter = self._infer_chapter(book, page)
        clean_rects = self._sanitize_rects(rects)
        now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

        with self._lock:
            payload = self.get_captures(slug, session_id)
            captures: list[dict[str, Any]] = list(payload.get("captures", []))
            existing = next((c for c in captures if c["id"] == cid), None)

            if existing is not None:
                if note is not None:
                    existing["note"] = str(note).strip()
                if sentence and not existing.get("contextSentence"):
                    existing["contextSentence"] = sentence
                if clean_rects:
                    existing["rects"] = clean_rects
                result_item = existing
            else:
                result_item = {
                    "id": cid,
                    "term": cleaned_term,
                    "chapter": chapter,
                    "page": page,
                    "contextSentence": sentence,
                    "note": (note or "").strip(),
                    "capturedAt": now_iso,
                    "source": "live-app",
                    "status": "new",
                }
                if clean_rects:
                    result_item["rects"] = clean_rects
                captures.append(result_item)

            new_payload = {"book": slug, "sessionId": session_id, "captures": captures}
            validate_captures_json(new_payload, str(cap_path))
            cap_path.parent.mkdir(parents=True, exist_ok=True)
            cap_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return result_item

    def patch_capture(
        self,
        slug: str,
        session_id: str,
        capture_id: str,
        note: str | None = None,
        status: str | None = None,
    ) -> dict[str, Any]:
        cap_path = self._captures_path(slug, session_id)
        with self._lock:
            payload = self.get_captures(slug, session_id)
            captures = list(payload.get("captures", []))
            target = next((c for c in captures if c["id"] == capture_id), None)
            if target is None:
                raise FileNotFoundError(f"Capture not found: {capture_id}")
            if note is not None:
                target["note"] = str(note).strip()
            if status is not None:
                target["status"] = str(status)
            new_payload = {"book": slug, "sessionId": session_id, "captures": captures}
            validate_captures_json(new_payload, str(cap_path))
            cap_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return target

    def delete_capture(self, slug: str, session_id: str, capture_id: str) -> bool:
        cap_path = self._captures_path(slug, session_id)
        with self._lock:
            payload = self.get_captures(slug, session_id)
            captures = list(payload.get("captures", []))
            remaining = [c for c in captures if c["id"] != capture_id]
            if len(remaining) == len(captures):
                return False
            new_payload = {"book": slug, "sessionId": session_id, "captures": remaining}
            validate_captures_json(new_payload, str(cap_path))
            cap_path.parent.mkdir(parents=True, exist_ok=True)
            cap_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return True

    def lookup_word(self, slug: str, word: str) -> dict[str, Any]:
        cleaned = re.sub(r"\s+", " ", (word or "")).strip(" \t\r\n.,;:!?\"'()[]{}")
        if not cleaned:
            return {"source": "offline", "term": "", "ipa": "", "partOfSpeech": "", "meaning": "", "arabicHint": "", "audioUrl": ""}

        # 1. Check track glossary.json first
        try:
            track_dir = self._track_dir(slug)
            glossary_path = track_dir / "vocab" / "glossary.json"
            if glossary_path.exists():
                glossary = load_json(glossary_path)
                lowered = cleaned.lower()
                for entry in glossary.get("entries", []):
                    if (entry.get("term") or "").strip().lower() == lowered:
                        return {
                            "source": "glossary",
                            "term": entry["term"],
                            "ipa": entry.get("ipa", ""),
                            "syllables": entry.get("syllables", ""),
                            "partOfSpeech": entry.get("partOfSpeech", ""),
                            "meaning": entry.get("simpleMeaning", ""),
                            "arabicHint": entry.get("arabicHint", ""),
                            "workplaceExample": entry.get("workplaceExample", ""),
                            "audioUrl": "",
                        }
        except (FileNotFoundError, InvalidIdentifierError):
            pass

        # 2. Cached online Dictionary API lookup (single English words only)
        cache_key = cleaned.lower()
        if cache_key in self._lookup_cache:
            return self._lookup_cache[cache_key]

        try:
            fetched = self._dictionary_fetcher(cache_key)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError):
            fetched = None

        if fetched and fetched.get("meaning"):
            result = {
                "source": "dictionary",
                "term": cleaned,
                "ipa": fetched.get("ipa", ""),
                "partOfSpeech": fetched.get("partOfSpeech", ""),
                "meaning": fetched.get("meaning", ""),
                "arabicHint": "",
                "audioUrl": fetched.get("audioUrl", ""),
            }
            self._lookup_cache[cache_key] = result
            return result

        return {
            "source": "offline",
            "term": cleaned,
            "ipa": "",
            "partOfSpeech": "",
            "meaning": "",
            "arabicHint": "",
            "audioUrl": "",
        }
