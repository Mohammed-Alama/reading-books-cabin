from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

VALID_TRACK_STATUSES = {"active", "planned", "completed"}
VALID_CHAPTER_STATUSES = {"completed", "in_progress", "upcoming"}
VALID_CAPTURE_SOURCES = {"pdf-highlight", "live-app", "manual"}
VALID_CAPTURE_STATUSES = {"new", "curated", "skipped"}
VALID_CARD_STYLES = {"concept", "scenario", "vocab"}
VALID_HINT_KINDS = {"stop", "swap", "tip", "question"}
VALID_NOTE_KINDS = {"question", "insight"}


class SchemaError(ValueError):
    """Raised when a Cabin OS YAML or JSON data file violates its contract."""


def _require_dict(obj: Any, path: str, label: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise SchemaError(f"{path}: {label} must be an object/mapping")
    return obj


def _require_str(obj: dict[str, Any], key: str, path: str, label: str, allow_empty: bool = False) -> str:
    if key not in obj or not isinstance(obj[key], str):
        raise SchemaError(f"{path}: {label}.{key} must be a string")
    if not allow_empty and not obj[key].strip():
        raise SchemaError(f"{path}: {label}.{key} must be a non-empty string")
    return obj[key]


def _require_int(obj: dict[str, Any], key: str, path: str, label: str) -> int:
    val = obj.get(key)
    if isinstance(val, bool) or not isinstance(val, int):
        raise SchemaError(f"{path}: {label}.{key} must be an integer")
    return val


def _require_enum(obj: dict[str, Any], key: str, allowed: set[str], path: str, label: str) -> str:
    val = _require_str(obj, key, path, label)
    if val not in allowed:
        raise SchemaError(f"{path}: {label}.{key} must be one of {sorted(allowed)}, got {val!r}")
    return val


def validate_cabin_config(data: Any, path: str = "cabin/config.yaml") -> None:
    root = _require_dict(data, path, "root")
    cabin = _require_dict(root.get("cabin"), path, "cabin")
    _require_str(cabin, "name", path, "cabin")
    _require_str(cabin, "platform", path, "cabin")
    _require_str(cabin, "chatUrl", path, "cabin")
    _require_str(cabin, "defaultSchedule", path, "cabin")
    if "siteBaseUrl" in cabin and not isinstance(cabin["siteBaseUrl"], str):
        raise SchemaError(f"{path}: cabin.siteBaseUrl must be a string")

    tracks = root.get("tracks")
    if not isinstance(tracks, list):
        raise SchemaError(f"{path}: tracks must be a list")
    for idx, item in enumerate(tracks):
        t = _require_dict(item, path, f"tracks[{idx}]")
        _require_str(t, "slug", path, f"tracks[{idx}]")
        _require_enum(t, "status", VALID_TRACK_STATUSES, path, f"tracks[{idx}]")


def validate_book_yaml(data: Any, path: str = "book.yaml") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "slug", path, "book")
    _require_str(root, "title", path, "book")
    _require_str(root, "subtitle", path, "book", allow_empty=True)
    authors = root.get("authors")
    if not isinstance(authors, list) or not all(isinstance(a, str) and a.strip() for a in authors):
        raise SchemaError(f"{path}: book.authors must be a list of non-empty strings")
    _require_str(root, "localPdf", path, "book", allow_empty=True)
    _require_enum(root, "status", VALID_TRACK_STATUSES, path, "book")
    _require_int(root, "currentChapter", path, "book")

    chapters = root.get("chapters")
    if not isinstance(chapters, list):
        raise SchemaError(f"{path}: book.chapters must be a list")
    for idx, ch in enumerate(chapters):
        c = _require_dict(ch, path, f"chapters[{idx}]")
        _require_int(c, "number", path, f"chapters[{idx}]")
        _require_str(c, "title", path, f"chapters[{idx}]")
        if "startPage" in c and c["startPage"] is not None:
            _require_int(c, "startPage", path, f"chapters[{idx}]")
        if "endPage" in c and c["endPage"] is not None:
            _require_int(c, "endPage", path, f"chapters[{idx}]")
        _require_enum(c, "status", VALID_CHAPTER_STATUSES, path, f"chapters[{idx}]")

    if "lastBookmark" in root and root["lastBookmark"] is not None:
        bm = _require_dict(root["lastBookmark"], path, "book.lastBookmark")
        _require_int(bm, "page", path, "book.lastBookmark")
        _require_int(bm, "chapter", path, "book.lastBookmark")
        if "scrollRatio" in bm and bm["scrollRatio"] is not None:
            sr = bm["scrollRatio"]
            if isinstance(sr, bool) or not isinstance(sr, (int, float)) or not (0.0 <= float(sr) <= 1.0):
                raise SchemaError(f"{path}: book.lastBookmark.scrollRatio must be a number in [0.0, 1.0]")
        for opt_str in ("snippet", "sessionId", "savedAt"):
            if opt_str in bm and bm[opt_str] is not None:
                _require_str(bm, opt_str, path, "book.lastBookmark", allow_empty=True)


def _validate_rects_list(rects: Any, path: str, label: str) -> None:
    if not isinstance(rects, list):
        raise SchemaError(f"{path}: {label}.rects must be a list")
    for r_idx, rect in enumerate(rects):
        r = _require_dict(rect, path, f"{label}.rects[{r_idx}]")
        for coord in ("x", "y", "w", "h"):
            val = r.get(coord)
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise SchemaError(f"{path}: {label}.rects[{r_idx}].{coord} must be a number")
            if not (0.0 <= float(val) <= 1.0):
                raise SchemaError(f"{path}: {label}.rects[{r_idx}].{coord} must be in [0.0, 1.0], got {val!r}")


def validate_captures_json(data: Any, path: str = "captures.json") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "book", path, "captures")
    _require_str(root, "sessionId", path, "captures")
    items = root.get("captures")
    if not isinstance(items, list):
        raise SchemaError(f"{path}: captures must be a list")
    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        c = _require_dict(item, path, f"captures[{idx}]")
        cid = _require_str(c, "id", path, f"captures[{idx}]")
        if cid in seen_ids:
            raise SchemaError(f"{path}: duplicate capture id {cid!r}")
        seen_ids.add(cid)
        _require_str(c, "term", path, f"captures[{idx}]")
        _require_int(c, "chapter", path, f"captures[{idx}]")
        _require_int(c, "page", path, f"captures[{idx}]")
        _require_str(c, "contextSentence", path, f"captures[{idx}]", allow_empty=True)
        _require_str(c, "note", path, f"captures[{idx}]", allow_empty=True)
        _require_str(c, "capturedAt", path, f"captures[{idx}]")
        _require_enum(c, "source", VALID_CAPTURE_SOURCES, path, f"captures[{idx}]")
        _require_enum(c, "status", VALID_CAPTURE_STATUSES, path, f"captures[{idx}]")
        if "rects" in c and c["rects"] is not None:
            _validate_rects_list(c["rects"], path, f"captures[{idx}]")
        for opt_field in ("ipa", "partOfSpeech", "meaning", "techMeaning", "arabicHint", "syllables", "lookupSource"):
            if opt_field in c and c[opt_field] is not None:
                _require_str(c, opt_field, path, f"captures[{idx}]", allow_empty=True)


def validate_glossary_json(data: Any, path: str = "glossary.json") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "book", path, "glossary")
    entries = root.get("entries")
    if not isinstance(entries, list):
        raise SchemaError(f"{path}: entries must be a list")
    seen_ids: set[str] = set()
    for idx, item in enumerate(entries):
        e = _require_dict(item, path, f"entries[{idx}]")
        eid = _require_str(e, "id", path, f"entries[{idx}]")
        if eid in seen_ids:
            raise SchemaError(f"{path}: duplicate glossary id {eid!r}")
        seen_ids.add(eid)
        for field in (
            "term",
            "ipa",
            "syllables",
            "partOfSpeech",
            "simpleMeaning",
            "arabicHint",
            "bookContext",
            "workplaceExample",
            "speakingPrompt",
            "sessionId",
        ):
            _require_str(e, field, path, f"entries[{idx}]")
        _require_int(e, "chapter", path, f"entries[{idx}]")
        _require_int(e, "page", path, f"entries[{idx}]")
        tags = e.get("tags")
        if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
            raise SchemaError(f"{path}: entries[{idx}].tags must be a list of strings")


def validate_cards_json(data: Any, path: str = "cards.json") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "book", path, "cards")
    _require_str(root, "title", path, "cards")
    _require_str(root, "subtitle", path, "cards", allow_empty=True)
    chapters = root.get("chapters")
    if not isinstance(chapters, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in chapters.items()):
        raise SchemaError(f"{path}: chapters must be a string-to-string mapping")

    cards = root.get("cards")
    if not isinstance(cards, list):
        raise SchemaError(f"{path}: cards must be a list")
    seen_ids: set[str] = set()
    for idx, item in enumerate(cards):
        c = _require_dict(item, path, f"cards[{idx}]")
        cid = _require_str(c, "id", path, f"cards[{idx}]")
        if cid in seen_ids:
            raise SchemaError(f"{path}: duplicate card id {cid!r}")
        seen_ids.add(cid)
        _require_int(c, "chapter", path, f"cards[{idx}]")
        _require_enum(c, "cardStyle", VALID_CARD_STYLES, path, f"cards[{idx}]")
        _require_str(c, "type", path, f"cards[{idx}]")
        if "tipNumber" in c and c["tipNumber"] is not None:
            _require_int(c, "tipNumber", path, f"cards[{idx}]")
        _require_str(c, "tipName", path, f"cards[{idx}]")
        _require_str(c, "question", path, f"cards[{idx}]")
        _require_str(c, "answer", path, f"cards[{idx}]")
        _require_str(c, "discussion", path, f"cards[{idx}]", allow_empty=True)
        _require_str(c, "speakerNote", path, f"cards[{idx}]", allow_empty=True)
        if "sourceRef" in c:
            _require_str(c, "sourceRef", path, f"cards[{idx}]", allow_empty=True)
        if "tags" in c:
            if not isinstance(c["tags"], list) or not all(isinstance(t, str) for t in c["tags"]):
                raise SchemaError(f"{path}: cards[{idx}].tags must be a list of strings")
        if "pdfAnchor" in c and c["pdfAnchor"] is not None:
            anchor = _require_dict(c["pdfAnchor"], path, f"cards[{idx}].pdfAnchor")
            _require_int(anchor, "page", path, f"cards[{idx}].pdfAnchor")
            if "quote" in anchor:
                _require_str(anchor, "quote", path, f"cards[{idx}].pdfAnchor", allow_empty=True)
            if "sectionTitle" in anchor:
                _require_str(anchor, "sectionTitle", path, f"cards[{idx}].pdfAnchor", allow_empty=True)
            if "rects" in anchor and anchor["rects"] is not None:
                _validate_rects_list(anchor["rects"], path, f"cards[{idx}].pdfAnchor")
        if "relatedSections" in c and c["relatedSections"] is not None:
            rel_list = c["relatedSections"]
            if not isinstance(rel_list, list):
                raise SchemaError(f"{path}: cards[{idx}].relatedSections must be a list")
            for r_idx, rel in enumerate(rel_list):
                item_rel = _require_dict(rel, path, f"cards[{idx}].relatedSections[{r_idx}]")
                _require_str(item_rel, "label", path, f"cards[{idx}].relatedSections[{r_idx}]")
                _require_int(item_rel, "page", path, f"cards[{idx}].relatedSections[{r_idx}]")
                if "cardId" in item_rel and item_rel["cardId"] is not None:
                    _require_str(item_rel, "cardId", path, f"cards[{idx}].relatedSections[{r_idx}]", allow_empty=True)


def validate_reading_hints_json(data: Any, path: str = "reading-hints.json") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "book", path, "readingHints")
    hints = root.get("hints")
    if not isinstance(hints, list):
        raise SchemaError(f"{path}: hints must be a list")
    seen_ids: set[str] = set()
    for idx, item in enumerate(hints):
        h = _require_dict(item, path, f"hints[{idx}]")
        hid = _require_str(h, "id", path, f"hints[{idx}]")
        if hid in seen_ids:
            raise SchemaError(f"{path}: duplicate hint id {hid!r}")
        seen_ids.add(hid)
        _require_int(h, "page", path, f"hints[{idx}]")
        _require_enum(h, "kind", VALID_HINT_KINDS, path, f"hints[{idx}]")
        _require_str(h, "title", path, f"hints[{idx}]")
        _require_str(h, "body", path, f"hints[{idx}]", allow_empty=True)
        if "y" in h and h["y"] is not None:
            yv = h["y"]
            if isinstance(yv, bool) or not isinstance(yv, (int, float)) or not (0.0 <= float(yv) <= 1.0):
                raise SchemaError(f"{path}: hints[{idx}].y must be a number in [0.0, 1.0]")


def validate_notes_json(data: Any, path: str = "notes.json") -> None:
    root = _require_dict(data, path, "root")
    _require_str(root, "book", path, "notes")
    _require_str(root, "sessionId", path, "notes")
    items = root.get("items")
    if not isinstance(items, list):
        raise SchemaError(f"{path}: items must be a list")
    seen_ids: set[str] = set()
    for idx, item in enumerate(items):
        n = _require_dict(item, path, f"items[{idx}]")
        nid = _require_str(n, "id", path, f"items[{idx}]")
        if nid in seen_ids:
            raise SchemaError(f"{path}: duplicate note id {nid!r}")
        seen_ids.add(nid)
        _require_enum(n, "kind", VALID_NOTE_KINDS, path, f"items[{idx}]")
        _require_str(n, "text", path, f"items[{idx}]")
        _require_int(n, "page", path, f"items[{idx}]")
        _require_int(n, "chapter", path, f"items[{idx}]")
        _require_str(n, "createdAt", path, f"items[{idx}]")
        if "resolved" in n and not isinstance(n["resolved"], bool):
            raise SchemaError(f"{path}: items[{idx}].resolved must be a boolean")


def load_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_repo(root: Path) -> list[Path]:
    checked: list[Path] = []
    config_path = root / "cabin" / "config.yaml"
    if not config_path.exists():
        raise SchemaError(f"Missing required cabin config: {config_path}")
    config = load_yaml(config_path)
    validate_cabin_config(config, str(config_path))
    checked.append(config_path)

    for track_meta in config["tracks"]:
        slug = track_meta["slug"]
        track_dir = root / "tracks" / slug
        book_path = track_dir / "book.yaml"
        if not book_path.exists():
            raise SchemaError(f"Track {slug!r} registered in cabin/config.yaml is missing {book_path}")
        validate_book_yaml(load_yaml(book_path), str(book_path))
        checked.append(book_path)

        glossary_path = track_dir / "vocab" / "glossary.json"
        if glossary_path.exists():
            validate_glossary_json(load_json(glossary_path), str(glossary_path))
            checked.append(glossary_path)

        cards_path = track_dir / "decks" / "cards.json"
        if cards_path.exists():
            validate_cards_json(load_json(cards_path), str(cards_path))
            checked.append(cards_path)

        hints_path = track_dir / "reading-hints.json"
        if hints_path.exists():
            validate_reading_hints_json(load_json(hints_path), str(hints_path))
            checked.append(hints_path)

        sessions_dir = track_dir / "sessions"
        if sessions_dir.exists():
            for cap_path in sorted(sessions_dir.glob("*/captures.json")):
                validate_captures_json(load_json(cap_path), str(cap_path))
                checked.append(cap_path)
            for note_path in sorted(sessions_dir.glob("*/notes.json")):
                validate_notes_json(load_json(note_path), str(note_path))
                checked.append(note_path)

    return checked


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Cabin OS YAML/JSON files.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root path")
    parser.add_argument("--check-all", action="store_true", help="Validate cabin config and all registered tracks")
    args = parser.parse_args()
    if args.check_all:
        checked = validate_repo(args.root.resolve())
        print(f"OK: validated {len(checked)} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
