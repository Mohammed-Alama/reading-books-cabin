import json
from pathlib import Path
import pymupdf
import yaml

from scripts.link_cards_to_pdf import link_track_cards


def test_link_track_cards_anchors_lines_parses_related_sections_and_hints(tmp_path: Path):
    (tmp_path / "books").mkdir()
    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text(
        (72, 100),
        "Topic 1. It's Your Life\n"
        "Tip 3: You Have Agency\n"
        "Take ownership of your career.\n"
        "RELATED SECTIONS INCLUDE\n"
        "- Topic 2, Broken Windows\n",
        fontsize=12,
    )
    p2 = doc.new_page()
    p2.insert_text(
        (72, 100),
        "Topic 2. Broken Windows\n"
        "Tip 5: Don't Live with Broken Windows\n"
        "Fix bad designs early.\n"
        "RELATED SECTIONS INCLUDE\n"
        "- Topic 1, It's Your Life\n",
        fontsize=12,
    )
    doc.set_toc(
        [
            [1, "1. Philosophy", 1],
            [2, "Topic 1. It's Your Life", 1],
            [2, "Topic 2. Broken Windows", 2],
        ]
    )
    doc.save(tmp_path / "books" / "demo-book.pdf")
    doc.close()

    track = tmp_path / "tracks" / "demo-book"
    (track / "decks").mkdir(parents=True)
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Book",
                "subtitle": "",
                "authors": ["Ada"],
                "localPdf": "books/demo-book.pdf",
                "status": "active",
                "currentChapter": 1,
                "chapters": [{"number": 1, "title": "Philosophy", "startPage": 1, "endPage": 2, "status": "in_progress"}],
            }
        ),
        encoding="utf-8",
    )
    (track / "decks" / "cards.json").write_text(
        json.dumps(
            {
                "book": "demo-book",
                "title": "Demo Book",
                "subtitle": "",
                "chapters": {"1": "Ch 1: Philosophy"},
                "cards": [
                    {
                        "id": "ch1-t3",
                        "chapter": 1,
                        "cardStyle": "concept",
                        "type": "Tip",
                        "tipNumber": 3,
                        "tipName": "You Have Agency",
                        "question": "What is your power?",
                        "answer": "You have agency.",
                        "discussion": "",
                        "speakerNote": "",
                    },
                    {
                        "id": "ch1-t5",
                        "chapter": 1,
                        "cardStyle": "concept",
                        "type": "Tip",
                        "tipNumber": 5,
                        "tipName": "Don't Live with Broken Windows",
                        "question": "Why fix broken windows?",
                        "answer": "Prevents entropy.",
                        "discussion": "",
                        "speakerNote": "",
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    stats = link_track_cards(track, tmp_path, generate_hints=True)
    assert stats["exact_anchors"] == 2
    assert stats["cards_with_related"] == 2
    assert stats["hints_total"] == 4

    updated = json.loads((track / "decks" / "cards.json").read_text(encoding="utf-8"))
    c1, c2 = updated["cards"]
    assert c1["pdfAnchor"]["page"] == 1
    assert len(c1["pdfAnchor"]["rects"]) >= 1
    assert c1["relatedSections"] == [{"label": "Topic 2. Broken Windows", "page": 2, "cardId": "ch1-t5"}]
    assert c2["pdfAnchor"]["page"] == 2
    assert c2["relatedSections"] == [{"label": "Topic 1. It's Your Life", "page": 1, "cardId": "ch1-t3"}]

    hints = json.loads((track / "reading-hints.json").read_text(encoding="utf-8"))
    assert len(hints["hints"]) == 4
