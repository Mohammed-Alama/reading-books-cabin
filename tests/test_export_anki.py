import csv
import json
from pathlib import Path
import zipfile
import yaml

from scripts.export_anki import export_track_anki, stable_guid


def _seed_track(tmp_path: Path) -> Path:
    track = tmp_path / "tracks" / "demo-book"
    (track / "decks").mkdir(parents=True)
    (track / "vocab").mkdir(parents=True)
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Book",
                "subtitle": "Edition 1",
                "authors": ["Ada"],
                "localPdf": "books/demo-book.pdf",
                "status": "active",
                "currentChapter": 1,
                "chapters": [{"number": 1, "title": "Ch 1", "startPage": 1, "endPage": 10, "status": "in_progress"}],
            }
        ),
        encoding="utf-8",
    )
    (track / "decks" / "cards.json").write_text(
        json.dumps(
            {
                "book": "demo-book",
                "title": "Demo Book",
                "subtitle": "Edition 1",
                "chapters": {"1": "Ch 1: Foundations"},
                "cards": [
                    {
                        "id": "ch1-t1",
                        "chapter": 1,
                        "cardStyle": "concept",
                        "type": "Tip",
                        "tipNumber": 1,
                        "tipName": "Care About Craft",
                        "question": "Why care about craft?",
                        "answer": "Because quality compounds.",
                        "discussion": "Where did craftsmanship pay off for you?",
                        "speakerNote": "Opening mindset.",
                        "sourceRef": "Ch 1, Tip 1",
                        "tags": ["craft"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (track / "vocab" / "glossary.json").write_text(
        json.dumps(
            {
                "book": "demo-book",
                "entries": [
                    {
                        "id": "demo-book:vocab:orthogonality",
                        "term": "orthogonality",
                        "ipa": "/ɔːrˌθɒɡ.əˈnæl.ə.ti/",
                        "syllables": "or-thog-o-NAL-i-ty",
                        "partOfSpeech": "noun",
                        "simpleMeaning": "Independence between components.",
                        "arabicHint": "استقلالية المكونات",
                        "bookContext": "Orthogonality reduces side effects.",
                        "workplaceExample": "Keeping auth orthogonal helped testing.",
                        "speakingPrompt": "Use orthogonality to describe your API.",
                        "chapter": 1,
                        "page": 5,
                        "sessionId": "01-chapter-1",
                        "tags": ["design"],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return track


def test_stable_guid_is_deterministic():
    assert stable_guid("ch1-t1") == stable_guid("ch1-t1")
    assert stable_guid("ch1-t1") != stable_guid("ch1-t2")


def test_export_track_anki_builds_apkg_and_utf8_bom_csv(tmp_path: Path):
    track = _seed_track(tmp_path)
    apkg_path, csv_path, counts = export_track_anki(track)

    assert apkg_path.exists()
    assert csv_path.exists()
    assert counts == {"concept_cards": 1, "vocab_cards": 1}

    with zipfile.ZipFile(apkg_path, "r") as zf:
        names = set(zf.namelist())
        assert "collection.anki2" in names or "collection.anki21" in names

    raw_bytes = csv_path.read_bytes()
    assert raw_bytes.startswith(b"\xef\xbb\xbf")
    rows = list(csv.DictReader(csv_path.read_text(encoding="utf-8-sig").splitlines()))
    assert len(rows) == 2
    assert rows[0]["kind"] == "concept"
    assert rows[1]["kind"] == "vocab"
    assert "استقلالية المكونات" in rows[1]["back"]
