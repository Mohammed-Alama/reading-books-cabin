import json
from pathlib import Path
import yaml

from scripts.build_site import build_site


def _make_mini_repo(tmp_path: Path) -> Path:
    repo = tmp_path
    (repo / "cabin").mkdir()
    (repo / "cabin" / "config.yaml").write_text(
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
    track = repo / "tracks" / "demo-book"
    (track / "decks" / "exports").mkdir(parents=True)
    (track / "vocab").mkdir(parents=True)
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
                "subtitle": "Sub",
                "chapters": {"1": "Ch 1: Intro"},
                "cards": [
                    {
                        "id": "ch1-t1",
                        "chapter": 1,
                        "cardStyle": "concept",
                        "type": "Tip",
                        "tipNumber": 1,
                        "tipName": "Care",
                        "question": "Why care?",
                        "answer": "Quality matters.",
                        "discussion": "Discuss.",
                        "speakerNote": "Note.",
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
                        "id": "demo-book:vocab:pragmatic",
                        "term": "pragmatic",
                        "ipa": "/præɡˈmæt.ɪk/",
                        "syllables": "prag-MAT-ic",
                        "partOfSpeech": "adjective",
                        "simpleMeaning": "Practical and realistic.",
                        "arabicHint": "عملي وواقعي",
                        "bookContext": "Be a pragmatic programmer.",
                        "workplaceExample": "We chose a pragmatic rollout plan.",
                        "speakingPrompt": "When was your team pragmatic last sprint?",
                        "chapter": 1,
                        "page": 3,
                        "sessionId": "01-chapter-1",
                        "tags": ["mindset"],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (track / "decks" / "exports" / "demo-book.apkg").write_bytes(b"PK\x03\x04dummy")
    (track / "decks" / "exports" / "demo-book.csv").write_text("id,front,back\n", encoding="utf-8")
    (track / "sessions" / "01-chapter-1" / "recap.md").write_text("# Session 1\nGreat session.", encoding="utf-8")
    return repo


def test_build_site_renders_hub_deck_vocab_and_copies_downloads(tmp_path: Path):
    repo = _make_mini_repo(tmp_path)
    templates_dir = Path("templates").resolve()
    out_dir = tmp_path / "docs"
    build_site(repo_root=repo, templates_dir=templates_dir, out_dir=out_dir)

    hub_html = (out_dir / "index.html").read_text(encoding="utf-8")
    deck_html = (out_dir / "tracks" / "demo-book" / "deck.html").read_text(encoding="utf-8")
    vocab_html = (out_dir / "tracks" / "demo-book" / "vocab.html").read_text(encoding="utf-8")

    for content in (hub_html, deck_html, vocab_html):
        assert "{{" not in content
        assert "}}" not in content

    assert "Reading Tech Books" in hub_html
    assert "tracks/demo-book/deck.html" in hub_html
    assert "tracks/demo-book/vocab.html" in hub_html
    assert "Why care?" in deck_html
    assert "pragmatic" in vocab_html
    assert "عملي وواقعي" in vocab_html
    assert (out_dir / "tracks" / "demo-book" / "downloads" / "demo-book.apkg").exists()
    assert (out_dir / "tracks" / "demo-book" / "downloads" / "demo-book.csv").exists()
