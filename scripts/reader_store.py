from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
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
import yaml

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.export_words import (
    collect_track_captures,
    export_captures_csv,
    export_captures_pdf,
    select_track_cards_for_export,
)
from scripts.extract_pdf_highlights import _find_surrounding_sentence, _normalize_slug
from scripts.schemas import (
    load_json,
    load_yaml,
    validate_book_yaml,
    validate_captures_json,
    validate_notes_json,
    validate_reading_hints_json,
)
from scripts.pronunciation import get_pronunciation
from scripts.tech_terms import lookup_tech_meaning
from scripts.word_card_png import render_word_card_png

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DICTIONARY_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
GOOGLE_TRANSLATE_AR_URL = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ar&dt=t&dt=bd&q={q}"
GOOGLE_TTS_URL = "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl={lang}&q={q}"


def fetch_arabic_translation(text: str, timeout: float = 2.5) -> str:
    """Fetch a concise Arabic translation (primary + up to 2 common alternatives) for an English word or idiom."""
    cleaned = re.sub(r"\s+", " ", (text or "")).strip()[:120]
    if not cleaned:
        return ""
    url = GOOGLE_TRANSLATE_AR_URL.format(q=urllib.parse.quote(cleaned))
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not isinstance(data, list) or not data:
        return ""

    primary = "".join(seg[0] for seg in (data[0] or []) if isinstance(seg, list) and seg and seg[0]).strip()
    extras: list[str] = []
    if len(data) > 1 and isinstance(data[1], list):
        for group in data[1][:2]:
            if isinstance(group, list) and len(group) > 1 and isinstance(group[1], list):
                for cand in group[1][:2]:
                    c_str = str(cand).strip()
                    if c_str and c_str != primary and c_str not in extras:
                        extras.append(c_str)

    parts = ([primary] if primary else []) + extras[:2]
    # Avoid returning untranslated ASCII text as an Arabic hint
    arabic_parts = [p for p in parts if re.search(r"[\u0600-\u06FF]", p)]
    return " / ".join(arabic_parts)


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
    ipa = ""
    audio_url = ""
    candidates: list[tuple[int, int, str, str]] = []
    obscure_re = re.compile(r'^\s*\((?:with\s+"|archaic|obsolete|rare|dialect|dated|historical)', re.IGNORECASE)

    for e_idx, entry in enumerate(data):
        if not ipa and entry.get("phonetic"):
            ipa = entry["phonetic"]
        for phon in entry.get("phonetics") or []:
            if not ipa and phon.get("text"):
                ipa = phon["text"]
            if not audio_url and phon.get("audio"):
                audio_url = phon["audio"]
        for m_idx, m in enumerate(entry.get("meanings") or []):
            defs = [d.get("definition", "").strip() for d in (m.get("definitions") or []) if d.get("definition")]
            if not defs:
                continue
            pos = (m.get("partOfSpeech") or "").strip()
            # Prefer a clear, non-archaic definition within this part of speech
            chosen_def = next((d for d in defs if not obscure_re.search(d)), defs[0])
            # Score: heavily penalize obscure/rare single-def meanings; reward richer everyday senses
            score = len(defs) * 10
            if obscure_re.search(chosen_def):
                score -= 50
            if pos in ("adjective", "verb", "noun", "adverb"):
                score += 5
            candidates.append((score, -(e_idx * 100 + m_idx), pos, chosen_def))

    part_of_speech = ""
    meaning = ""
    if candidates:
        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        _, _, part_of_speech, meaning = candidates[0]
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
        arabic_fetcher: Callable[[str], str] | None = None,
    ) -> None:
        self.repo_root = repo_root.resolve()
        self._lock = threading.Lock()
        self._lookup_cache: dict[str, dict[str, Any]] = {}
        self._tts_cache: dict[tuple[str, str], bytes] = {}
        self._dictionary_fetcher = dictionary_fetcher or fetch_dictionary_api
        self._tts_fetcher = tts_fetcher or fetch_google_tts
        if arabic_fetcher is not None:
            self._arabic_fetcher = arabic_fetcher
        elif dictionary_fetcher is not None:
            self._arabic_fetcher = lambda _word: ""
        else:
            self._arabic_fetcher = fetch_arabic_translation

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

    def _notes_path(self, slug: str, session_id: str) -> Path:
        validate_slug(session_id, "session id")
        track_dir = self._track_dir(slug)
        sessions_root = (track_dir / "sessions").resolve()
        note_path = (sessions_root / session_id / "notes.json").resolve()
        if not note_path.is_relative_to(sessions_root):
            raise InvalidIdentifierError(f"Unsafe session path: {session_id!r}")
        return note_path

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
                    "lastBookmark": book.get("lastBookmark"),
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

    def get_glossary(self, slug: str) -> dict[str, Any]:
        track_dir = self._track_dir(slug)
        glossary_path = track_dir / "vocab" / "glossary.json"
        if not glossary_path.exists():
            return {"book": slug, "entries": []}
        return load_json(glossary_path)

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

    def _ensure_pronunciation(self, item: dict[str, Any]) -> dict[str, Any]:
        term = str(item.get("term") or "").strip()
        if not term:
            return item
        if not item.get("ipa") or not item.get("syllables"):
            pron = get_pronunciation(term)
            if not item.get("ipa") and pron.get("ipa"):
                item["ipa"] = pron["ipa"]
            if not item.get("syllables") and pron.get("syllables"):
                item["syllables"] = pron["syllables"]
        return item

    def get_captures(self, slug: str, session_id: str) -> dict[str, Any]:
        cap_path = self._captures_path(slug, session_id)
        if not cap_path.exists():
            return {"book": slug, "sessionId": session_id, "captures": []}
        data = load_json(cap_path)
        for c in data.get("captures", []):
            self._ensure_pronunciation(c)
        return data

    def get_all_captures(self, slug: str) -> dict[str, Any]:
        track_dir = self._track_dir(slug)
        _, captures, _ = collect_track_captures(track_dir, session_id=None)
        for c in captures:
            self._ensure_pronunciation(c)
        return {"book": slug, "captures": captures}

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
        ipa: str | None = None,
        part_of_speech: str | None = None,
        meaning: str | None = None,
        tech_meaning: str | None = None,
        arabic_hint: str | None = None,
        syllables: str | None = None,
        lookup_source: str | None = None,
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

        # Auto-enrich dictionary metadata if the client didn't supply it yet
        resolved_ipa = (ipa or "").strip()
        resolved_pos = (part_of_speech or "").strip()
        resolved_meaning = (meaning or "").strip()
        resolved_tech = (tech_meaning or "").strip() or lookup_tech_meaning(cleaned_term)
        resolved_arabic = (arabic_hint or "").strip()
        resolved_syllables = (syllables or "").strip()
        resolved_source = (lookup_source or "").strip()
        if not resolved_meaning and not resolved_ipa and not resolved_pos:
            looked = self.lookup_word(slug, cleaned_term)
            resolved_ipa = (looked.get("ipa") or "").strip()
            resolved_pos = (looked.get("partOfSpeech") or "").strip()
            resolved_meaning = (looked.get("meaning") or "").strip()
            resolved_tech = resolved_tech or (looked.get("techMeaning") or "").strip()
            resolved_arabic = (looked.get("arabicHint") or "").strip()
            resolved_syllables = (looked.get("syllables") or "").strip()
            resolved_source = (looked.get("source") or "").strip()

        # Mandatory pronunciation guarantee: every captured word ALWAYS gets IPA & syllables
        if not resolved_ipa or not resolved_syllables:
            pron = get_pronunciation(cleaned_term)
            resolved_ipa = resolved_ipa or pron.get("ipa", "")
            resolved_syllables = resolved_syllables or pron.get("syllables", "")

        def _apply_dict_fields(target: dict[str, Any], overwrite_empty_only: bool = False) -> None:
            pairs = (
                ("ipa", resolved_ipa),
                ("partOfSpeech", resolved_pos),
                ("meaning", resolved_meaning),
                ("techMeaning", resolved_tech),
                ("arabicHint", resolved_arabic),
                ("syllables", resolved_syllables),
                ("lookupSource", resolved_source),
            )
            for key, val in pairs:
                if not val:
                    continue
                if overwrite_empty_only and target.get(key):
                    continue
                target[key] = val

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
                _apply_dict_fields(existing, overwrite_empty_only=True)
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
                _apply_dict_fields(result_item, overwrite_empty_only=False)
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
        ipa: str | None = None,
        part_of_speech: str | None = None,
        meaning: str | None = None,
        tech_meaning: str | None = None,
        arabic_hint: str | None = None,
        syllables: str | None = None,
        lookup_source: str | None = None,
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
            for key, val in (
                ("ipa", ipa),
                ("partOfSpeech", part_of_speech),
                ("meaning", meaning),
                ("techMeaning", tech_meaning),
                ("arabicHint", arabic_hint),
                ("syllables", syllables),
                ("lookupSource", lookup_source),
            ):
                if val is not None and str(val).strip():
                    target[key] = str(val).strip()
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

    def save_bookmark(
        self,
        slug: str,
        page: int,
        chapter: int | None = None,
        scroll_ratio: float | None = None,
        snippet: str = "",
        session_id: str = "",
        next_reader: str = "",
    ) -> dict[str, Any]:
        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            raise ValueError("Bookmark page must be a positive integer")
        track_dir = self._track_dir(slug)
        book_path = track_dir / "book.yaml"
        now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

        with self._lock:
            book = load_yaml(book_path)
            resolved_ch = int(chapter) if (isinstance(chapter, int) and not isinstance(chapter, bool) and chapter >= 1) else self._infer_chapter(book, page)
            clean_snippet = re.sub(r"\s+", " ", (snippet or "")).strip()[:220]
            bm: dict[str, Any] = {
                "page": int(page),
                "chapter": resolved_ch,
                "snippet": clean_snippet,
                "sessionId": (session_id or "").strip(),
                "savedAt": now_iso,
            }
            if scroll_ratio is not None:
                bm["scrollRatio"] = max(0.0, min(1.0, round(float(scroll_ratio), 4)))
            book["currentChapter"] = resolved_ch
            book["lastBookmark"] = bm
            validate_book_yaml(book, str(book_path))
            book_path.write_text(yaml.safe_dump(book, sort_keys=False, allow_unicode=True), encoding="utf-8")

        # Keep private member nextReader strictly inside .gitignore'd reader-state.json
        state = self.load_state()
        bookmarks_private = dict(state.get("bookmarks") or {})
        bookmarks_private[slug] = {
            **bm,
            "nextReader": re.sub(r"\s+", " ", (next_reader or "")).strip(),
        }
        self.save_state({"bookmarks": bookmarks_private})
        return {**bm, "nextReader": bookmarks_private[slug]["nextReader"]}

    def get_notes(self, slug: str, session_id: str) -> dict[str, Any]:
        note_path = self._notes_path(slug, session_id)
        if not note_path.exists():
            return {"book": slug, "sessionId": session_id, "items": []}
        return load_json(note_path)

    def add_note(
        self,
        slug: str,
        session_id: str,
        *,
        kind: str = "question",
        text: str = "",
        page: int = 1,
        chapter: int | None = None,
    ) -> dict[str, Any]:
        cleaned = re.sub(r"\s+", " ", (text or "")).strip()
        if not cleaned:
            raise ValueError("Note text cannot be empty")
        if isinstance(page, bool) or not isinstance(page, int) or page < 1:
            raise ValueError("Page must be a positive integer")
        track_dir = self._track_dir(slug)
        book = load_yaml(track_dir / "book.yaml")
        note_path = self._notes_path(slug, session_id)
        resolved_ch = int(chapter) if (isinstance(chapter, int) and not isinstance(chapter, bool) and chapter >= 1) else self._infer_chapter(book, page)
        now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
        nid = f"{slug}:{kind}:p{page}:{_normalize_slug(cleaned)[:32]}"

        with self._lock:
            payload = self.get_notes(slug, session_id)
            items = list(payload.get("items", []))
            existing_ids = {i["id"] for i in items}
            base_id = nid
            suffix = 2
            while nid in existing_ids:
                nid = f"{base_id}-{suffix}"
                suffix += 1
            item = {
                "id": nid,
                "kind": kind if kind in ("question", "insight") else "question",
                "text": cleaned,
                "page": int(page),
                "chapter": resolved_ch,
                "createdAt": now_iso,
                "resolved": False,
            }
            items.append(item)
            new_payload = {"book": slug, "sessionId": session_id, "items": items}
            validate_notes_json(new_payload, str(note_path))
            note_path.parent.mkdir(parents=True, exist_ok=True)
            note_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return item

    def patch_note(
        self,
        slug: str,
        session_id: str,
        note_id: str,
        *,
        text: str | None = None,
        resolved: bool | None = None,
        kind: str | None = None,
    ) -> dict[str, Any]:
        note_path = self._notes_path(slug, session_id)
        with self._lock:
            payload = self.get_notes(slug, session_id)
            items = list(payload.get("items", []))
            target = next((n for n in items if n["id"] == note_id), None)
            if target is None:
                raise FileNotFoundError(f"Note not found: {note_id}")
            if text is not None and str(text).strip():
                target["text"] = re.sub(r"\s+", " ", str(text)).strip()
            if resolved is not None:
                target["resolved"] = bool(resolved)
            if kind is not None and kind in ("question", "insight"):
                target["kind"] = kind
            new_payload = {"book": slug, "sessionId": session_id, "items": items}
            validate_notes_json(new_payload, str(note_path))
            note_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return target

    def delete_note(self, slug: str, session_id: str, note_id: str) -> bool:
        note_path = self._notes_path(slug, session_id)
        with self._lock:
            payload = self.get_notes(slug, session_id)
            items = list(payload.get("items", []))
            remaining = [n for n in items if n["id"] != note_id]
            if len(remaining) == len(items):
                return False
            new_payload = {"book": slug, "sessionId": session_id, "items": remaining}
            validate_notes_json(new_payload, str(note_path))
            note_path.write_text(json.dumps(new_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            return True

    def render_capture_card_png(self, slug: str, session_id: str, capture_id: str) -> tuple[bytes, str]:
        track_dir = self._track_dir(slug)
        book = load_yaml(track_dir / "book.yaml")
        payload = self.get_captures(slug, session_id)
        cap = next((c for c in payload.get("captures", []) if c["id"] == capture_id), None)
        if cap is None:
            raise FileNotFoundError(f"Capture not found: {capture_id}")
        entry = dict(cap)
        if entry.get("term") and (not entry.get("meaning") or not entry.get("arabicHint") or not entry.get("techMeaning") or not entry.get("ipa")):
            info = self.lookup_word(slug, str(entry["term"]))
            for k in ("ipa", "partOfSpeech", "meaning", "techMeaning", "arabicHint", "syllables"):
                if info.get(k) and not entry.get(k):
                    entry[k] = info[k]
        self._ensure_pronunciation(entry)
        png = render_word_card_png(
            term=str(entry.get("term") or ""),
            ipa=str(entry.get("ipa") or ""),
            syllables=str(entry.get("syllables") or ""),
            part_of_speech=str(entry.get("partOfSpeech") or ""),
            meaning=str(entry.get("meaning") or ""),
            tech_meaning=str(entry.get("techMeaning") or ""),
            arabic_hint=str(entry.get("arabicHint") or ""),
            context_sentence=str(entry.get("contextSentence") or ""),
            book_title=book["title"],
            chapter=entry.get("chapter"),
            page=entry.get("page"),
        )
        fname = f"{_normalize_slug(str(entry.get('term') or 'word'))}-word-card.png"
        return png, fname

    def wrap_up_session(self, slug: str, session_id: str, **kwargs: Any) -> dict[str, Any]:
        from scripts.session_wrapup import run_session_wrapup

        return run_session_wrapup(self, slug=slug, session_id=session_id, **kwargs)

    def export_words(
        self,
        slug: str,
        fmt: str,
        session_id: str | None = None,
        include_cards: bool = False,
        include_cloze: bool = False,
        chapter: int | None = None,
        readers: list[str] | None = None,
    ) -> tuple[bytes, str, str]:
        """Export captured words (and optional flashcards + reader recognition) as PDF or UTF-8 BOM CSV."""
        track_dir = self._track_dir(slug)
        if session_id is not None:
            validate_slug(session_id, "session id")
        book, captures, label = collect_track_captures(track_dir, session_id=session_id)

        raw_readers = readers if readers is not None else self.load_state().get("readers") or []
        seen_r: set[str] = set()
        clean_readers: list[str] = []
        for r in raw_readers:
            name = re.sub(r"\s+", " ", str(r or "")).strip()
            if name and name.lower() not in seen_r:
                seen_r.add(name.lower())
                clean_readers.append(name)

        # Lazily enrich any older captures missing dictionary, techMeaning, or Arabic fields before exporting
        enriched: list[dict[str, Any]] = []
        for item in captures:
            entry = dict(item)
            if entry.get("term") and not entry.get("techMeaning"):
                tm = lookup_tech_meaning(str(entry["term"]))
                if tm:
                    entry["techMeaning"] = tm
            if (not entry.get("meaning") or not entry.get("arabicHint") or not entry.get("ipa")) and entry.get("term"):
                info = self.lookup_word(slug, str(entry["term"]))
                for k in ("ipa", "partOfSpeech", "meaning", "techMeaning", "arabicHint", "syllables"):
                    if info.get(k) and not entry.get(k):
                        entry[k] = info[k]
            self._ensure_pronunciation(entry)
            enriched.append(entry)

        suffix = session_id if session_id else "all-words"
        if fmt == "csv":
            data = export_captures_csv(enriched, book_title=book["title"], session_id=label, readers=clean_readers)
            return data, "text/csv; charset=utf-8", f"{slug}-{suffix}-words.csv"
        if fmt == "pdf":
            selected_cards = (
                select_track_cards_for_export(
                    track_dir,
                    captures=enriched,
                    session_id=session_id,
                    chapter=chapter,
                    book=book,
                )
                if include_cards
                else []
            )
            session_notes: list[dict[str, Any]] = []
            if session_id is not None:
                session_notes = list(self.get_notes(slug, session_id).get("items", []))
            else:
                sessions_dir = track_dir / "sessions"
                if sessions_dir.exists():
                    for npath in sorted(sessions_dir.glob("*/notes.json")):
                        session_notes.extend(load_json(npath).get("items", []))

            data = export_captures_pdf(
                enriched,
                book_title=book["title"],
                book_subtitle=book.get("subtitle", ""),
                session_label=label,
                authors=book.get("authors", []),
                cards=selected_cards,
                readers=clean_readers,
                notes=session_notes,
                include_cloze=include_cloze,
            )
            fname = f"{slug}-{suffix}-study-pack.pdf" if (include_cards or include_cloze) else f"{slug}-{suffix}-words.pdf"
            return data, "application/pdf", fname
        raise ValueError(f"Unsupported export format: {fmt!r}")

    def lookup_word(self, slug: str, word: str) -> dict[str, Any]:
        cleaned = re.sub(r"\s+", " ", (word or "")).strip(" \t\r\n.,;:!?\"'()[]{}")
        if not cleaned:
            return {"source": "offline", "term": "", "ipa": "", "partOfSpeech": "", "meaning": "", "techMeaning": "", "arabicHint": "", "audioUrl": ""}

        tech_meaning = lookup_tech_meaning(cleaned)
        fallback_pron = get_pronunciation(cleaned)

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
                            "ipa": entry.get("ipa", "") or fallback_pron["ipa"],
                            "syllables": entry.get("syllables", "") or fallback_pron["syllables"],
                            "partOfSpeech": entry.get("partOfSpeech", ""),
                            "meaning": entry.get("simpleMeaning", ""),
                            "techMeaning": tech_meaning,
                            "arabicHint": entry.get("arabicHint", ""),
                            "workplaceExample": entry.get("workplaceExample", ""),
                            "audioUrl": "",
                        }
        except (FileNotFoundError, InvalidIdentifierError):
            pass

        # 2. Cached online Dictionary API + Arabic translation lookup in parallel
        cache_key = cleaned.lower()
        if cache_key in self._lookup_cache:
            return self._lookup_cache[cache_key]

        def _safe_dict() -> dict[str, str] | None:
            try:
                return self._dictionary_fetcher(cache_key)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError):
                return None

        def _safe_arabic() -> str:
            try:
                return (self._arabic_fetcher(cache_key) or "").strip()
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError, ValueError):
                return ""

        with ThreadPoolExecutor(max_workers=2) as pool:
            f_dict = pool.submit(_safe_dict)
            f_ar = pool.submit(_safe_arabic)
            fetched = f_dict.result()
            arabic_hint = f_ar.result()

        resolved_ipa = ((fetched or {}).get("ipa") or "").strip() or fallback_pron["ipa"]
        resolved_syl = fallback_pron["syllables"]

        if (fetched and fetched.get("meaning")) or arabic_hint:
            result = {
                "source": "dictionary" if (fetched and fetched.get("meaning")) else "translate",
                "term": cleaned,
                "ipa": resolved_ipa,
                "syllables": resolved_syl,
                "partOfSpeech": (fetched or {}).get("partOfSpeech", ""),
                "meaning": (fetched or {}).get("meaning", ""),
                "techMeaning": tech_meaning,
                "arabicHint": arabic_hint,
                "audioUrl": (fetched or {}).get("audioUrl", ""),
            }
            self._lookup_cache[cache_key] = result
            return result

        return {
            "source": "offline",
            "term": cleaned,
            "ipa": resolved_ipa,
            "syllables": resolved_syl,
            "partOfSpeech": "",
            "meaning": "",
            "techMeaning": tech_meaning,
            "arabicHint": "",
            "audioUrl": "",
        }
