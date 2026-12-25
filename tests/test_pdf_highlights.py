from pathlib import Path
import json
import pymupdf
import pytest

from scripts.extract_pdf_highlights import (
    extract_highlights_from_pdf,
    merge_captures,
    extract_toc,
    extract_pages_text,
    parse_page_range,
)
from scripts.schemas import validate_captures_json


def _make_annotated_pdf(path: Path) -> Path:
    doc = pymupdf.open()
    page1 = doc.new_page()
    text1 = (
        "Chapter One introduces pragmatic thinking. "
        "Good systems embrace orthogonality so components stay decoupled. "
        "Always check assumptions early."
    )
    page1.insert_text((72, 100), text1, fontsize=12)
    rects = page1.search_for("orthogonality")
    annot = page1.add_highlight_annot(rects[0])
    annot.set_info(content="key architecture word")
    annot.update()

    page2 = doc.new_page()
    text2 = "Avoid software entropy by fixing broken windows quickly."
    page2.insert_text((72, 100), text2, fontsize=12)
    rects2 = page2.search_for("entropy")
    page2.add_underline_annot(rects2[0])

    doc.set_toc([
        [1, "Chapter 1: Philosophy", 1],
        [1, "Chapter 2: Approach", 2],
    ])
    doc.save(path)
    doc.close()
    return path


def test_parse_page_range():
    assert parse_page_range("5") == (5, 5)
    assert parse_page_range("10-25") == (10, 25)
    with pytest.raises(ValueError):
        parse_page_range("25-10")


def test_extract_highlights_captures_word_sentence_and_note(tmp_path: Path):
    pdf_path = _make_annotated_pdf(tmp_path / "sample.pdf")
    items = extract_highlights_from_pdf(
        pdf_path=pdf_path,
        book="sample-book",
        chapter=1,
        page_range=(1, 2),
    )
    assert len(items) == 2
    assert items[0]["term"] == "orthogonality"
    assert items[0]["page"] == 1
    assert "Good systems embrace orthogonality" in items[0]["contextSentence"]
    assert items[0]["note"] == "key architecture word"
    assert items[1]["term"] == "entropy"
    assert items[1]["page"] == 2
    assert "Avoid software entropy" in items[1]["contextSentence"]


def test_merge_captures_is_idempotent_and_preserves_curated(tmp_path: Path):
    out_path = tmp_path / "captures.json"
    first = [
        {
            "id": "sample-book:p1:orthogonality",
            "term": "orthogonality",
            "chapter": 1,
            "page": 1,
            "contextSentence": "Good systems embrace orthogonality.",
            "note": "",
            "capturedAt": "2026-12-25T16:00:00+02:00",
            "source": "pdf-highlight",
            "status": "new",
        }
    ]
    merged1 = merge_captures(out_path, "sample-book", "01-chapter-1", first)
    validate_captures_json(merged1, str(out_path))

    # Mark curated, then re-merge same capture + a new one
    merged1["captures"][0]["status"] = "curated"
    out_path.write_text(json.dumps(merged1, indent=2), encoding="utf-8")

    second = first + [
        {
            "id": "sample-book:p2:entropy",
            "term": "entropy",
            "chapter": 1,
            "page": 2,
            "contextSentence": "Avoid software entropy.",
            "note": "",
            "capturedAt": "2026-12-25T16:05:00+02:00",
            "source": "pdf-highlight",
            "status": "new",
        }
    ]
    merged2 = merge_captures(out_path, "sample-book", "01-chapter-1", second)
    assert len(merged2["captures"]) == 2
    assert merged2["captures"][0]["status"] == "curated"
    assert merged2["captures"][1]["term"] == "entropy"


def test_extract_toc_and_pages(tmp_path: Path):
    pdf_path = _make_annotated_pdf(tmp_path / "sample.pdf")
    toc = extract_toc(pdf_path)
    assert toc == [
        {"level": 1, "title": "Chapter 1: Philosophy", "page": 1},
        {"level": 1, "title": "Chapter 2: Approach", "page": 2},
    ]
    text = extract_pages_text(pdf_path, (2, 2))
    assert "software entropy" in text
    assert "orthogonality" not in text
