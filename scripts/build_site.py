from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import shutil
import sys
from typing import Any

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.schemas import load_json, load_yaml, validate_repo


def _safe_json_for_script(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _render_template(template_path: Path, replacements: dict[str, str]) -> str:
    content = template_path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        content = content.replace(key, value)
    return content


def build_site(repo_root: Path, templates_dir: Path | None = None, out_dir: Path | None = None) -> Path:
    repo_root = repo_root.resolve()
    templates_dir = (templates_dir or (repo_root / "templates")).resolve()
    out_dir = (out_dir or (repo_root / "docs")).resolve()

    validate_repo(repo_root)

    config = load_yaml(repo_root / "cabin" / "config.yaml")
    cabin_meta = config["cabin"]
    tracks_summary: list[dict[str, Any]] = []

    out_dir.mkdir(parents=True, exist_ok=True)
    tracks_out_root = out_dir / "tracks"
    tracks_out_root.mkdir(parents=True, exist_ok=True)

    for track_ref in config["tracks"]:
        slug = track_ref["slug"]
        track_dir = repo_root / "tracks" / slug
        book = load_yaml(track_dir / "book.yaml")

        cards_path = track_dir / "decks" / "cards.json"
        cards_data = (
            load_json(cards_path)
            if cards_path.exists()
            else {"book": slug, "title": book["title"], "subtitle": book.get("subtitle", ""), "chapters": {}, "cards": []}
        )

        glossary_path = track_dir / "vocab" / "glossary.json"
        glossary_data = (
            load_json(glossary_path)
            if glossary_path.exists()
            else {"book": slug, "entries": []}
        )

        track_out = tracks_out_root / slug
        track_out.mkdir(parents=True, exist_ok=True)

        deck_html = _render_template(
            templates_dir / "flashcard-deck.html",
            {
                "{{DECK_TITLE}}": html.escape(cards_data["title"]),
                "{{DECK_SUBTITLE}}": html.escape(cards_data.get("subtitle", "")),
                "{{DECK_DATA_JSON}}": _safe_json_for_script(cards_data),
            },
        )
        (track_out / "deck.html").write_text(deck_html, encoding="utf-8")

        vocab_html = _render_template(
            templates_dir / "vocab-sheet.html",
            {
                "{{BOOK_TITLE}}": html.escape(book["title"]),
                "{{BOOK_SUBTITLE}}": html.escape(book.get("subtitle", "")),
                "{{VOCAB_DATA_JSON}}": _safe_json_for_script(glossary_data),
            },
        )
        (track_out / "vocab.html").write_text(vocab_html, encoding="utf-8")

        concept_map_tpl = templates_dir / "concept-map.html"
        if concept_map_tpl.exists():
            map_html = _render_template(
                concept_map_tpl,
                {
                    "{{BOOK_TITLE}}": html.escape(book["title"]),
                    "{{MAP_DATA_JSON}}": _safe_json_for_script(cards_data),
                },
            )
            (track_out / "map.html").write_text(map_html, encoding="utf-8")

        downloads: dict[str, str] = {}
        exports_dir = track_dir / "decks" / "exports"
        if exports_dir.exists():
            dl_dir = track_out / "downloads"
            dl_dir.mkdir(parents=True, exist_ok=True)
            for ext in ("apkg", "csv"):
                src = exports_dir / f"{slug}.{ext}"
                if src.exists():
                    shutil.copy2(src, dl_dir / src.name)
                    downloads[ext] = f"tracks/{slug}/downloads/{src.name}"

        sessions: list[dict[str, str]] = []
        sessions_dir = track_dir / "sessions"
        if sessions_dir.exists():
            for recap in sorted(sessions_dir.glob("*/recap.md")):
                lines = recap.read_text(encoding="utf-8").splitlines()
                first_line = lines[0].lstrip("# ").strip() if lines else recap.parent.name
                sessions.append({"id": recap.parent.name, "title": first_line or recap.parent.name})

        chapters = book.get("chapters", [])
        completed_chapters = sum(1 for c in chapters if c.get("status") == "completed")

        tracks_summary.append(
            {
                "slug": slug,
                "title": book["title"],
                "subtitle": book.get("subtitle", ""),
                "authors": book.get("authors", []),
                "status": book["status"],
                "currentChapter": book.get("currentChapter", 1),
                "totalChapters": len(chapters),
                "completedChapters": completed_chapters,
                "cardCount": len(cards_data.get("cards", [])),
                "vocabCount": len(glossary_data.get("entries", [])),
                "deckUrl": f"tracks/{slug}/deck.html",
                "vocabUrl": f"tracks/{slug}/vocab.html",
                "mapUrl": f"tracks/{slug}/map.html",
                "downloads": downloads,
                "sessions": sessions,
            }
        )

    hub_payload = {"cabin": cabin_meta, "tracks": tracks_summary}
    hub_html = _render_template(
        templates_dir / "hub.html",
        {
            "{{CABIN_NAME}}": html.escape(cabin_meta["name"]),
            "{{CHAT_URL}}": html.escape(cabin_meta["chatUrl"]),
            "{{DEFAULT_SCHEDULE}}": html.escape(cabin_meta["defaultSchedule"]),
            "{{HUB_DATA_JSON}}": _safe_json_for_script(hub_payload),
        },
    )
    (out_dir / "index.html").write_text(hub_html, encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    return out_dir


def main() -> int:
    parser = argparse.ArgumentParser(description="Build static GitHub Pages site in docs/.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root path")
    args = parser.parse_args()
    out_dir = build_site(args.root.resolve())
    print(f"Built Cabin OS static site in {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
