import json
from pathlib import Path
import pymupdf
import pytest
import yaml

from scripts.reader_store import ReaderStore, InvalidIdentifierError


def _seed_reader_repo(tmp_path: Path) -> Path:
    (tmp_path / "cabin" / "logs" / "private").mkdir(parents=True)
    (tmp_path / "books").mkdir()
    (tmp_path / "cabin" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "cabin": {
                    "name": "Reading Tech Books",
                    "platform": "HiredCamp",
                    "chatUrl": "https://hiredcamp.com/cabins/demo",
                    "defaultSchedule": "Sun-Thu 4:00 PM",
                    "siteBaseUrl": "",
                },
                "tracks": [{"slug": "demo-book", "status": "active"}],
            }
        ),
        encoding="utf-8",
    )

    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((72, 100), "Chapter One starts cleanly. Great teams value agency and craftsmanship.", fontsize=12)
    p2 = doc.new_page()
    p2.insert_text((72, 100), "Chapter Two covers design. Good systems embrace orthogonality for safer change.", fontsize=12)
    doc.save(tmp_path / "books" / "demo-book.pdf")
    doc.close()

    track = tmp_path / "tracks" / "demo-book"
    (track / "vocab").mkdir(parents=True)
    (track / "decks").mkdir(parents=True)
    (track / "sessions" / "01-chapter-1").mkdir(parents=True)
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Book",
                "subtitle": "Sub",
                "authors": ["Ada"],
                "localPdf": "books/demo-book.pdf",
                "status": "active",
                "currentChapter": 2,
                "chapters": [
                    {"number": 1, "title": "Philosophy", "startPage": 1, "endPage": 1, "status": "completed"},
                    {"number": 2, "title": "Approach", "startPage": 2, "endPage": 2, "status": "in_progress"},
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
                        "id": "demo-book:vocab:agency",
                        "term": "agency",
                        "ipa": "/ˈeɪ.dʒən.si/",
                        "syllables": "A-gen-cy",
                        "partOfSpeech": "noun",
                        "simpleMeaning": "Ability to act and make independent choices.",
                        "arabicHint": "القدرة على أخذ زمام المبادرة",
                        "bookContext": "Great teams value agency.",
                        "workplaceExample": "Engineers with agency propose fixes instead of waiting.",
                        "speakingPrompt": "When did you show agency this month?",
                        "chapter": 1,
                        "page": 1,
                        "sessionId": "01-chapter-1",
                        "tags": ["mindset"],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (track / "decks" / "cards.json").write_text(
        json.dumps({"book": "demo-book", "title": "Demo Book", "subtitle": "Sub", "chapters": {"1": "Ch 1"}, "cards": []}),
        encoding="utf-8",
    )
    return tmp_path


def test_list_tracks_and_pdf_path_resolution(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    payload = store.list_tracks()
    assert len(payload["tracks"]) == 1
    track = payload["tracks"][0]
    assert track["slug"] == "demo-book"
    assert track["pdfAvailable"] is True
    assert "01-chapter-1" in track["sessions"]
    assert store.get_pdf_path("demo-book").name == "demo-book.pdf"


def test_capture_upsert_extracts_sentence_infers_chapter_and_updates_note(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    item = store.upsert_capture(
        slug="demo-book",
        session_id="02-chapter-2",
        term="orthogonality",
        page=2,
        note="architecture term",
        rects=[{"x": 0.1, "y": 0.2, "w": 0.12, "h": 0.02}],
    )
    assert item["id"] == "demo-book:p2:orthogonality"
    assert item["chapter"] == 2
    assert item["source"] == "live-app"
    assert "Good systems embrace orthogonality" in item["contextSentence"]
    assert len(item["rects"]) == 1

    # Re-upsert preserves curated status while updating note
    cap_file = tmp_path / "tracks" / "demo-book" / "sessions" / "02-chapter-2" / "captures.json"
    raw = json.loads(cap_file.read_text(encoding="utf-8"))
    raw["captures"][0]["status"] = "curated"
    cap_file.write_text(json.dumps(raw), encoding="utf-8")

    updated = store.upsert_capture(
        slug="demo-book",
        session_id="02-chapter-2",
        term="orthogonality",
        page=2,
        note="updated note",
        rects=[{"x": 0.1, "y": 0.2, "w": 0.12, "h": 0.02}],
    )
    assert updated["status"] == "curated"
    assert updated["note"] == "updated note"

    patched = store.patch_capture("demo-book", "02-chapter-2", item["id"], note="patched note")
    assert patched["note"] == "patched note"

    deleted = store.delete_capture("demo-book", "02-chapter-2", item["id"])
    assert deleted is True
    assert store.get_captures("demo-book", "02-chapter-2")["captures"] == []


def test_lookup_checks_glossary_first_then_online_and_offline_fallback(tmp_path: Path):
    calls: list[str] = []

    def mock_fetcher(word: str) -> dict | None:
        calls.append(word)
        if word == "entropy":
            return {
                "ipa": "/ˈen.trə.pi/",
                "partOfSpeech": "noun",
                "meaning": "Gradual decline into disorder.",
                "audioUrl": "https://example.com/entropy.mp3",
            }
        raise TimeoutError("offline")

    store = ReaderStore(_seed_reader_repo(tmp_path), dictionary_fetcher=mock_fetcher)
    local_hit = store.lookup_word("demo-book", "Agency")
    assert local_hit["source"] == "glossary"
    assert local_hit["arabicHint"] == "القدرة على أخذ زمام المبادرة"
    assert calls == []

    online_hit = store.lookup_word("demo-book", "entropy")
    assert online_hit["source"] == "dictionary"
    assert online_hit["ipa"] == "/ˈen.trə.pi/"
    assert online_hit["audioUrl"] == "https://example.com/entropy.mp3"
    # Second call served from cache
    store.lookup_word("demo-book", "entropy")
    assert calls == ["entropy"]

    def mock_arabic(word: str) -> str:
        if word == "entropy":
            return "الإنتروبيا / الفوضى"
        if word == "break down":
            return "ينهار / يتحلل"
        return ""

    store_ar = ReaderStore(tmp_path, dictionary_fetcher=mock_fetcher, arabic_fetcher=mock_arabic)
    live_ar = store_ar.lookup_word("demo-book", "entropy")
    assert live_ar["source"] == "dictionary"
    assert live_ar["arabicHint"] == "الإنتروبيا / الفوضى"

    idiom_ar = store_ar.lookup_word("demo-book", "break down")
    assert idiom_ar["source"] == "translate"
    assert idiom_ar["arabicHint"] == "ينهار / يتحلل"

    offline_miss = store.lookup_word("demo-book", "orthogonality")
    assert offline_miss["source"] == "offline"
    assert offline_miss["term"] == "orthogonality"


def test_rejects_path_traversal_identifiers(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    with pytest.raises(InvalidIdentifierError):
        store.get_captures("../etc", "01-chapter-1")
    with pytest.raises(InvalidIdentifierError):
        store.get_captures("demo-book", "../../evil")


def test_tts_uses_google_fetcher_and_caches(tmp_path: Path):
    calls: list[str] = []

    def mock_tts(text: str, lang: str = "en") -> bytes:
        calls.append(f"{lang}:{text}")
        return b"\xff\xf3\x84fake-mp3-bytes"

    store = ReaderStore(_seed_reader_repo(tmp_path), tts_fetcher=mock_tts)
    audio1 = store.get_tts_audio("Model")
    audio2 = store.get_tts_audio("  model  ")
    assert audio1 == b"\xff\xf3\x84fake-mp3-bytes"
    assert audio2 == audio1
    assert calls == ["en:model"]

    with pytest.raises(ValueError):
        store.get_tts_audio("   ")
