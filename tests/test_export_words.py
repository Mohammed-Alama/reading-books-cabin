import csv
import io
import json
from pathlib import Path
import pymupdf

from scripts.export_words import CSV_COLUMNS, export_captures_csv, export_captures_pdf
from scripts.reader_store import ReaderStore
from tests.test_reader_store import _seed_reader_repo


SAMPLE_CAPTURES = [
    {
        "id": "demo-book:p1:agency",
        "term": "agency",
        "partOfSpeech": "noun",
        "ipa": "/ˈeɪ.dʒən.si/",
        "syllables": "A-gen-cy",
        "meaning": "Ability to act and make independent choices.",
        "arabicHint": "القدرة على أخذ زمام المبادرة",
        "contextSentence": "Great teams value agency and craftsmanship.",
        "note": "great word for engineering ownership discussions",
        "chapter": 1,
        "page": 1,
        "sessionId": "01-chapter-1",
        "capturedAt": "2026-12-25T04:00:00+02:00",
    },
    {
        "id": "demo-book:p2:certain",
        "term": "certain",
        "partOfSpeech": "adjective",
        "ipa": "/ˈsɝtņ/",
        "syllables": "CER-tain",
        "meaning": "Sure, positive, not doubting; definitely known.",
        "arabicHint": "متأكد / مؤكد",
        "contextSentence": "Be certain that changes stay localized.",
        "note": "",
        "chapter": 2,
        "page": 2,
        "sessionId": "02-chapter-2",
        "capturedAt": "2026-12-25T04:05:00+02:00",
    },
]


def test_export_captures_csv_includes_utf8_bom_and_all_dictionary_fields():
    raw = export_captures_csv(SAMPLE_CAPTURES, book_title="Demo Book", session_id="02-chapter-2")
    assert raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text)))
    assert rows[0] == CSV_COLUMNS
    assert len(rows) == 3
    assert rows[1][0] == "agency"
    assert rows[1][1] == "noun"
    assert rows[1][2] == "/ˈeɪ.dʒən.si/"
    assert rows[1][4] == "Ability to act and make independent choices."
    assert rows[1][5] == ""
    assert rows[1][6] == "القدرة على أخذ زمام المبادرة"
    assert rows[2][0] == "certain"
    assert rows[2][2] == "/ˈsɝtņ/"


def test_export_captures_pdf_renders_styled_multipage_document():
    # Generate enough cards to verify multi-page pagination and running headers/footers
    many = []
    for i in range(1, 10):
        item = dict(SAMPLE_CAPTURES[i % 2])
        item["term"] = f"{item['term']}-{i}"
        item["page"] = i
        many.append(item)

    pdf_bytes = export_captures_pdf(
        many,
        book_title="The Pragmatic Programmer",
        book_subtitle="Your Journey to Mastery",
        session_label="02-chapter-2",
        authors=["David Thomas", "Andrew Hunt"],
        generated_at="Dec 25, 2026",
    )
    assert pdf_bytes.startswith(b"%PDF-")
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    try:
        assert len(doc) >= 2
        page1_text = doc[0].get_text("text").replace("\xad", "-").replace("\xa0", " ")
        assert "The Pragmatic Programmer" in page1_text
        assert "READING TECH BOOKS" in page1_text
        assert "certain-1" in page1_text
        assert "adjective" in page1_text
        assert "Sure, positive, not doubting" in page1_text
        assert f"Page 1 of {len(doc)}" in page1_text
        assert f"Page {len(doc)} of {len(doc)}" in doc[-1].get_text("text")
        assert len(pdf_bytes) < 500_000  # Font subsetting keeps PDFs lightweight
    finally:
        doc.close()


def test_upsert_capture_auto_enriches_dictionary_metadata_and_exports(tmp_path: Path):
    def mock_fetcher(word: str) -> dict | None:
        if word == "orthogonality":
            return {
                "ipa": "/ɔːˌθɒɡ.əˈnæl.ə.ti/",
                "partOfSpeech": "noun",
                "meaning": "Independence between components so changing one does not affect others.",
                "audioUrl": "",
            }
        return None

    store = ReaderStore(_seed_reader_repo(tmp_path), dictionary_fetcher=mock_fetcher)
    # 1. Auto-enriches from local glossary
    saved_glossary = store.upsert_capture(slug="demo-book", session_id="01-chapter-1", term="agency", page=1)
    assert saved_glossary["ipa"] == "/ˈeɪ.dʒən.si/"
    assert saved_glossary["partOfSpeech"] == "noun"
    assert saved_glossary["meaning"] == "Ability to act and make independent choices."
    assert saved_glossary["arabicHint"] == "القدرة على أخذ زمام المبادرة"
    assert saved_glossary["lookupSource"] == "glossary"

    # 2. Auto-enriches from online dictionary AND software engineering glossary
    saved_dict = store.upsert_capture(slug="demo-book", session_id="02-chapter-2", term="orthogonality", page=2)
    assert saved_dict["ipa"] == "/ɔːˌθɒɡ.əˈnæl.ə.ti/"
    assert saved_dict["partOfSpeech"] == "noun"
    assert "Independence between components" in saved_dict["meaning"]
    assert "independence" in saved_dict["techMeaning"].lower()
    assert saved_dict["lookupSource"] == "dictionary"

    # 3. Verify persisted in captures.json and exported across all sessions
    cap_path = tmp_path / "tracks" / "demo-book" / "sessions" / "02-chapter-2" / "captures.json"
    stored = json.loads(cap_path.read_text(encoding="utf-8"))
    assert stored["captures"][0]["meaning"] == saved_dict["meaning"]

    csv_bytes, ctype, fname = store.export_words("demo-book", fmt="csv", session_id=None)
    assert "text/csv" in ctype
    assert fname == "demo-book-all-words-words.csv"
    decoded = csv_bytes.decode("utf-8-sig")
    assert "agency" in decoded and "orthogonality" in decoded

    pdf_bytes, ptype, pfname = store.export_words("demo-book", fmt="pdf", session_id="02-chapter-2")
    assert ptype == "application/pdf"
    assert pfname == "demo-book-02-chapter-2-words.pdf"
    assert pdf_bytes.startswith(b"%PDF-")


def test_export_captures_pdf_with_flashcards_study_pack(tmp_path: Path):
    repo = _seed_reader_repo(tmp_path)
    cards_path = repo / "tracks" / "demo-book" / "decks" / "cards.json"
    cards_path.write_text(
        json.dumps(
            {
                "book": "demo-book",
                "title": "Demo Book",
                "subtitle": "Sub",
                "chapters": {"1": "Philosophy", "2": "Approach"},
                "cards": [
                    {
                        "id": "ch2-tip14",
                        "chapter": 2,
                        "cardStyle": "concept",
                        "type": "Concept",
                        "tipNumber": 14,
                        "tipName": "Eliminate Effects Between Unrelated Things",
                        "question": "Why does orthogonality reduce risk when changing code?",
                        "answer": "Because decoupled components isolate side effects to a single module.",
                        "discussion": "Share a time a tiny change broke an unrelated feature.",
                        "speakerNote": "",
                        "pdfAnchor": {"page": 2, "sectionTitle": "Topic 10. Orthogonality"},
                        "relatedSections": [{"label": "Topic 3. Software Entropy", "page": 1}],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    store = ReaderStore(repo, dictionary_fetcher=lambda _w: None)
    store.upsert_capture(slug="demo-book", session_id="02-chapter-2", term="orthogonality", page=2, meaning="Independence")

    pdf_bytes, ctype, fname = store.export_words(
        "demo-book",
        fmt="pdf",
        session_id="02-chapter-2",
        include_cards=True,
        readers=["Reader One", "Reader Two", "Reader Three"],
    )
    assert ctype == "application/pdf"
    assert fname == "demo-book-02-chapter-2-study-pack.pdf"
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    try:
        full_text = "\n".join(p.get_text("text") for p in doc).replace("\xa0", " ").replace("\xad", "-")
        assert "STUDY PACK (VOCABULARY + FLASHCARDS)" in full_text
        assert "Session Readers & Contributors (3)" in full_text
        assert "Reader One" in full_text
        assert "Reader Three" in full_text
        assert "Captured Vocabulary (1)" in full_text
        assert "In Software Engineering:" in full_text
        assert "Flashcards & Teach-Back Prompts (1)" in full_text
        assert "Why does orthogonality reduce risk when changing code?" in full_text
        assert "Share a time a tiny change broke an unrelated feature." in full_text
        assert "Topic 3. Software Entropy (p.1)" in full_text
    finally:
        doc.close()

    csv_bytes, _, _ = store.export_words("demo-book", fmt="csv", session_id="02-chapter-2", readers=["Reader One", "Reader Two"])
    assert "Reader One · Reader Two" in csv_bytes.decode("utf-8-sig")
