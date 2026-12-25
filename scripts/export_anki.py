from __future__ import annotations

import argparse
import csv
import hashlib
import html
from pathlib import Path
import sys
from typing import Any

import genanki

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.schemas import (
    load_json,
    load_yaml,
    validate_book_yaml,
    validate_cards_json,
    validate_glossary_json,
)

CARD_CSS = """
.card {
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 16px;
  line-height: 1.6;
  color: #f0f1f4;
  background-color: #1e1f22;
  padding: 20px;
  text-align: left;
}
.badge {
  display: inline-block;
  font-size: 12px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 6px;
  background: #313438;
  color: #e5a93c;
  border: 1px solid #3f4146;
  margin-right: 6px;
}
.badge-teal { color: #38b2ac; }
.title { font-size: 20px; font-weight: 700; margin: 14px 0 8px; color: #f0f1f4; }
.prompt { font-size: 18px; font-weight: 600; margin: 12px 0; color: #ffffff; }
.box {
  background: #2b2d30;
  border: 1px solid #3f4146;
  border-radius: 10px;
  padding: 12px 14px;
  margin-top: 12px;
}
.label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #868a91;
  font-weight: 700;
  margin-bottom: 4px;
}
.ipa { font-family: "JetBrains Mono", monospace; color: #38b2ac; font-size: 14px; }
.arabic { direction: rtl; text-align: right; color: #e5a93c; font-size: 16px; }
"""


def _stable_int_id(seed: str) -> int:
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") & 0x7FFFFFFF


def stable_guid(seed: str) -> str:
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()[:16]


class _DeterministicNote(genanki.Note):
    def __init__(self, *args: Any, custom_guid: str, **kwargs: Any) -> None:
        self._custom_guid = custom_guid
        super().__init__(*args, **kwargs)

    @property
    def guid(self) -> str:
        return self._custom_guid


def _concept_model() -> genanki.Model:
    return genanki.Model(
        _stable_int_id("cabin-os:model:concept:v1"),
        "Reading Tech Cabin — Concept & Scenario",
        fields=[
            {"name": "ChapterBadge"},
            {"name": "StyleBadge"},
            {"name": "Title"},
            {"name": "Question"},
            {"name": "Answer"},
            {"name": "Discussion"},
            {"name": "SpeakerNote"},
        ],
        templates=[
            {
                "name": "Concept Card",
                "qfmt": (
                    '<div><span class="badge">{{ChapterBadge}}</span>'
                    '<span class="badge badge-teal">{{StyleBadge}}</span></div>'
                    '<div class="prompt">{{Question}}</div>'
                ),
                "afmt": (
                    "{{FrontSide}}<hr id=answer>"
                    '<div class="title">{{Title}}</div>'
                    '<div class="box"><div class="label">Core Takeaway</div>{{Answer}}</div>'
                    '{{#Discussion}}<div class="box"><div class="label">Discussion Prompt</div>{{Discussion}}</div>{{/Discussion}}'
                    '{{#SpeakerNote}}<div class="box"><div class="label">Speaker Note</div>{{SpeakerNote}}</div>{{/SpeakerNote}}'
                ),
            }
        ],
        css=CARD_CSS,
    )


def _vocab_model() -> genanki.Model:
    return genanki.Model(
        _stable_int_id("cabin-os:model:vocab:v1"),
        "Reading Tech Cabin — English Vocabulary",
        fields=[
            {"name": "Term"},
            {"name": "PartOfSpeech"},
            {"name": "BookContext"},
            {"name": "SpeakingPrompt"},
            {"name": "Pronunciation"},
            {"name": "SimpleMeaning"},
            {"name": "ArabicHint"},
            {"name": "WorkplaceExample"},
        ],
        templates=[
            {
                "name": "Vocab Card",
                "qfmt": (
                    '<div><span class="badge">ENGLISH VOCAB</span>'
                    '<span class="badge badge-teal">{{PartOfSpeech}}</span></div>'
                    '<div class="title">{{Term}}</div>'
                    '<div class="box"><div class="label">In the Book</div>{{BookContext}}</div>'
                    '<div class="box"><div class="label">Speaking Challenge</div>{{SpeakingPrompt}}</div>'
                ),
                "afmt": (
                    "{{FrontSide}}<hr id=answer>"
                    '<div class="ipa">{{Pronunciation}}</div>'
                    '<div class="box"><div class="label">Plain Meaning</div>{{SimpleMeaning}}</div>'
                    '<div class="box"><div class="label">Arabic Anchor</div><div class="arabic">{{ArabicHint}}</div></div>'
                    '<div class="box"><div class="label">Workplace Example</div>{{WorkplaceExample}}</div>'
                ),
            }
        ],
        css=CARD_CSS,
    )


def _esc(val: str) -> str:
    return html.escape(val or "")


def export_track_anki(track_dir: Path) -> tuple[Path, Path, dict[str, int]]:
    book_path = track_dir / "book.yaml"
    book = load_yaml(book_path)
    validate_book_yaml(book, str(book_path))

    slug = book["slug"]
    book_title = book["title"]

    cards_path = track_dir / "decks" / "cards.json"
    cards_data: dict[str, Any] = {"chapters": {}, "cards": []}
    if cards_path.exists():
        cards_data = load_json(cards_path)
        validate_cards_json(cards_data, str(cards_path))

    glossary_path = track_dir / "vocab" / "glossary.json"
    glossary_data: dict[str, Any] = {"entries": []}
    if glossary_path.exists():
        glossary_data = load_json(glossary_path)
        validate_glossary_json(glossary_data, str(glossary_path))

    deck = genanki.Deck(_stable_int_id(f"cabin-os:deck:{slug}"), f"Reading Tech Cabin::{book_title}")
    c_model = _concept_model()
    v_model = _vocab_model()

    csv_rows: list[dict[str, str]] = []
    chapters_map = cards_data.get("chapters", {})

    for card in cards_data.get("cards", []):
        ch_label = chapters_map.get(str(card["chapter"]), f"Chapter {card['chapter']}")
        tip_prefix = f"Tip {card['tipNumber']}: " if card.get("tipNumber") else ""
        full_title = f"{tip_prefix}{card['tipName']}"
        style_label = f"{card['cardStyle'].upper()} · {card['type'].upper()}"
        tags = [f"cabin::{slug}", f"ch::{card['chapter']}", f"style::{card['cardStyle']}"] + [
            t.replace(" ", "_") for t in card.get("tags", [])
        ]

        deck.add_note(
            _DeterministicNote(
                model=c_model,
                fields=[
                    _esc(ch_label),
                    _esc(style_label),
                    _esc(full_title),
                    _esc(card["question"]),
                    _esc(card["answer"]),
                    _esc(card.get("discussion", "")),
                    _esc(card.get("speakerNote", "")),
                ],
                tags=tags,
                custom_guid=stable_guid(f"{slug}:card:{card['id']}"),
            )
        )
        csv_rows.append(
            {
                "id": card["id"],
                "kind": card["cardStyle"],
                "chapter": ch_label,
                "front": f"{full_title} — {card['question']}",
                "back": f"{card['answer']} | Discussion: {card.get('discussion', '')}",
                "tags": " ".join(tags),
            }
        )

    for entry in glossary_data.get("entries", []):
        pronunciation = f"{entry['ipa']}  ({entry['syllables']})"
        tags = [f"cabin::{slug}", f"ch::{entry['chapter']}", "style::vocab"] + [
            t.replace(" ", "_") for t in entry.get("tags", [])
        ]
        deck.add_note(
            _DeterministicNote(
                model=v_model,
                fields=[
                    _esc(entry["term"]),
                    _esc(entry["partOfSpeech"]),
                    _esc(entry["bookContext"]),
                    _esc(entry["speakingPrompt"]),
                    _esc(pronunciation),
                    _esc(entry["simpleMeaning"]),
                    _esc(entry["arabicHint"]),
                    _esc(entry["workplaceExample"]),
                ],
                tags=tags,
                custom_guid=stable_guid(f"{slug}:vocab:{entry['id']}"),
            )
        )
        csv_rows.append(
            {
                "id": entry["id"],
                "kind": "vocab",
                "chapter": f"Chapter {entry['chapter']} (p.{entry['page']})",
                "front": f"{entry['term']} ({entry['partOfSpeech']}) — {entry['bookContext']}",
                "back": f"{pronunciation} | {entry['simpleMeaning']} | {entry['arabicHint']} | Example: {entry['workplaceExample']}",
                "tags": " ".join(tags),
            }
        )

    exports_dir = track_dir / "decks" / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    apkg_path = exports_dir / f"{slug}.apkg"
    csv_path = exports_dir / f"{slug}.csv"

    genanki.Package(deck).write_to_file(str(apkg_path))

    with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["id", "kind", "chapter", "front", "back", "tags"])
        writer.writeheader()
        writer.writerows(csv_rows)

    counts = {
        "concept_cards": len(cards_data.get("cards", [])),
        "vocab_cards": len(glossary_data.get("entries", [])),
    }
    return apkg_path, csv_path, counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a track's cards & vocab to Anki .apkg and .csv.")
    parser.add_argument("--track", type=Path, required=True, help="Path to tracks/<book-slug>")
    args = parser.parse_args()
    apkg_path, csv_path, counts = export_track_anki(args.track.resolve())
    print(
        f"Exported {counts['concept_cards']} concept/scenario card(s) and {counts['vocab_cards']} vocab card(s) "
        f"to {apkg_path} and {csv_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
