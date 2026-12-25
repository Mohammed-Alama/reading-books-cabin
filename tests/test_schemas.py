from pathlib import Path
import json
import yaml
import pytest

from scripts.schemas import (
    SchemaError,
    validate_cabin_config,
    validate_book_yaml,
    validate_captures_json,
    validate_glossary_json,
    validate_cards_json,
    validate_reading_hints_json,
    validate_repo,
)


def test_validate_cabin_config_accepts_valid():
    data = {
        "cabin": {
            "name": "Reading Tech Books",
            "platform": "HiredCamp",
            "chatUrl": "https://hiredcamp.com/cabins/abc",
            "defaultSchedule": "Sun-Thu 4:00 PM",
            "siteBaseUrl": "",
        },
        "tracks": [{"slug": "the-pragmatic-programmer", "status": "active"}],
    }
    validate_cabin_config(data, "cabin/config.yaml")


def test_validate_cabin_config_rejects_bad_track_status():
    data = {
        "cabin": {
            "name": "Reading Tech Books",
            "platform": "HiredCamp",
            "chatUrl": "https://hiredcamp.com/cabins/abc",
            "defaultSchedule": "Sun-Thu 4:00 PM",
        },
        "tracks": [{"slug": "tpp", "status": "invalid"}],
    }
    with pytest.raises(SchemaError, match="status"):
        validate_cabin_config(data, "cabin/config.yaml")


def test_validate_book_yaml_accepts_valid_and_rejects_missing_title():
    valid = {
        "slug": "the-pragmatic-programmer",
        "title": "The Pragmatic Programmer",
        "subtitle": "20th Anniversary Edition",
        "authors": ["David Thomas", "Andrew Hunt"],
        "localPdf": "books/the-pragmatic-programmer.pdf",
        "status": "active",
        "currentChapter": 2,
        "chapters": [
            {"number": 1, "title": "A Pragmatic Philosophy", "startPage": 1, "endPage": 34, "status": "completed"}
        ],
    }
    validate_book_yaml(valid, "book.yaml")

    broken = dict(valid)
    del broken["title"]
    with pytest.raises(SchemaError, match="title"):
        validate_book_yaml(broken, "book.yaml")


def test_validate_captures_json_checks_source_and_status():
    valid = {
        "book": "the-pragmatic-programmer",
        "sessionId": "02-chapter-2",
        "captures": [
            {
                "id": "the-pragmatic-programmer:p39:orthogonality",
                "term": "orthogonality",
                "chapter": 2,
                "page": 39,
                "contextSentence": "In computing, orthogonality means decoupling.",
                "note": "",
                "capturedAt": "2026-12-26T16:35:00+02:00",
                "source": "pdf-highlight",
                "status": "new",
            }
        ],
    }
    validate_captures_json(valid, "captures.json")

    bad = json.loads(json.dumps(valid))
    bad["captures"][0]["source"] = "unknown"
    with pytest.raises(SchemaError, match="source"):
        validate_captures_json(bad, "captures.json")


def test_validate_glossary_json_and_cards_json():
    glossary = {
        "book": "the-pragmatic-programmer",
        "entries": [
            {
                "id": "the-pragmatic-programmer:vocab:orthogonality",
                "term": "orthogonality",
                "ipa": "/ɔːrˌθɒɡ.əˈnæl.ə.ti/",
                "syllables": "or-thog-o-NAL-i-ty",
                "partOfSpeech": "noun",
                "simpleMeaning": "Independence between components.",
                "arabicHint": "استقلالية المكونات",
                "bookContext": "Orthogonality means decoupling.",
                "workplaceExample": "Keeping billing orthogonal made swaps safe.",
                "speakingPrompt": "Describe a non-orthogonal module you saw.",
                "chapter": 2,
                "page": 39,
                "sessionId": "02-chapter-2",
                "tags": ["design"],
            }
        ],
    }
    validate_glossary_json(glossary, "glossary.json")

    cards = {
        "book": "the-pragmatic-programmer",
        "title": "The Pragmatic Programmer",
        "subtitle": "Live Read-Aloud Study Deck",
        "chapters": {"1": "Ch 1: A Pragmatic Philosophy"},
        "cards": [
            {
                "id": "ch1-t1",
                "chapter": 1,
                "cardStyle": "concept",
                "type": "Tip",
                "tipNumber": 1,
                "tipName": "Care About Your Craft",
                "question": "Why care?",
                "answer": "Craft matters.",
                "discussion": "What does it look like under deadlines?",
                "speakerNote": "Attitude first.",
                "sourceRef": "Ch 1, Tip 1",
                "tags": ["craft"],
            }
        ],
    }
    validate_cards_json(cards, "cards.json")

    bad_cards = json.loads(json.dumps(cards))
    bad_cards["cards"][0]["cardStyle"] = "flashy"
    with pytest.raises(SchemaError, match="cardStyle"):
        validate_cards_json(bad_cards, "cards.json")


def test_validate_repo_walks_temp_structure(tmp_path: Path):
    (tmp_path / "cabin").mkdir()
    (tmp_path / "cabin" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "cabin": {
                    "name": "Reading Tech Books",
                    "platform": "HiredCamp",
                    "chatUrl": "https://hiredcamp.com/cabins/1",
                    "defaultSchedule": "Sun-Thu 4 PM",
                    "siteBaseUrl": "",
                },
                "tracks": [{"slug": "demo-book", "status": "planned"}],
            }
        )
    )
    track = tmp_path / "tracks" / "demo-book"
    (track / "vocab").mkdir(parents=True)
    (track / "decks").mkdir(parents=True)
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Book",
                "subtitle": "Sub",
                "authors": ["Author"],
                "localPdf": "books/demo-book.pdf",
                "status": "planned",
                "currentChapter": 1,
                "chapters": [],
            }
        )
    )
    (track / "vocab" / "glossary.json").write_text(json.dumps({"book": "demo-book", "entries": []}))
    (track / "decks" / "cards.json").write_text(
        json.dumps({"book": "demo-book", "title": "Demo Book", "subtitle": "Sub", "chapters": {}, "cards": []})
    )

    checked = validate_repo(tmp_path)
    assert len(checked) == 4


def test_validate_captures_json_accepts_valid_rects_and_rejects_out_of_bounds():
    valid = {
        "book": "the-pragmatic-programmer",
        "sessionId": "02-chapter-2",
        "captures": [
            {
                "id": "the-pragmatic-programmer:p92:orthogonality",
                "term": "orthogonality",
                "chapter": 2,
                "page": 92,
                "contextSentence": "Orthogonality means decoupling.",
                "note": "",
                "capturedAt": "2026-12-25T16:35:00+02:00",
                "source": "live-app",
                "status": "new",
                "rects": [{"x": 0.2, "y": 0.4, "w": 0.15, "h": 0.02}],
            }
        ],
    }
    validate_captures_json(valid, "captures.json")

    bad = json.loads(json.dumps(valid))
    bad["captures"][0]["rects"] = [{"x": 1.2, "y": 0.4, "w": 0.1, "h": 0.02}]
    with pytest.raises(SchemaError, match="rects"):
        validate_captures_json(bad, "captures.json")


def test_validate_card_pdf_anchor_related_sections_and_reading_hints():
    cards = {
        "book": "the-pragmatic-programmer",
        "title": "TPP",
        "subtitle": "",
        "chapters": {"1": "Ch 1"},
        "cards": [
            {
                "id": "ch1-t1",
                "chapter": 1,
                "cardStyle": "concept",
                "type": "Tip",
                "tipNumber": 1,
                "tipName": "Care About Your Craft",
                "question": "Why care?",
                "answer": "Craft matters.",
                "discussion": "",
                "speakerNote": "",
                "pdfAnchor": {
                    "page": 36,
                    "quote": "Care About Your Craft",
                    "sectionTitle": "Topic 1. It's Your Life",
                    "rects": [{"x": 0.1, "y": 0.2, "w": 0.5, "h": 0.03}],
                },
                "relatedSections": [
                    {"label": "Topic 22: Engineering Daybooks", "page": 185, "cardId": "ch3-t30"}
                ],
            }
        ],
    }
    validate_cards_json(cards, "cards.json")

    hints = {
        "book": "the-pragmatic-programmer",
        "hints": [
            {
                "id": "hint-p36-stop",
                "page": 36,
                "kind": "stop",
                "title": "Teach-Back Pause",
                "body": "Ask the reader to explain agency in their own words.",
                "y": 0.15,
            }
        ],
    }
    validate_reading_hints_json(hints, "reading-hints.json")

    bad_hints = json.loads(json.dumps(hints))
    bad_hints["hints"][0]["kind"] = "unknown"
    with pytest.raises(SchemaError, match="kind"):
        validate_reading_hints_json(bad_hints, "reading-hints.json")
