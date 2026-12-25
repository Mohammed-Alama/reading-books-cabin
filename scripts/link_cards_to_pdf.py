from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re
import sys
from typing import Any

import pymupdf

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.schemas import (
    load_json,
    load_yaml,
    validate_book_yaml,
    validate_cards_json,
    validate_reading_hints_json,
)

TOPIC_NUM_RE = re.compile(r"\bTopic\s+(\d+)\b", re.IGNORECASE)
RELATED_HEADER_RE = re.compile(r"RELATED\s+SECTIONS\s+INCLUDE", re.IGNORECASE)


def clean_toc_title(raw: str) -> str:
    text = html.unescape(raw or "").replace("\xa0", " ").strip()
    text = re.sub(r"\s+", " ", text)
    # Fix duplicated subtitle artifacts in some PDF bookmarks (e.g., "Topic 1. It's Your LifeIt's Your Life")
    m = re.match(r"^(Topic\s+\d+\.\s+)(.+)$", text)
    if m:
        prefix, body = m.groups()
        half = len(body) // 2
        if len(body) % 2 == 0 and body[:half] == body[half:]:
            text = prefix + body[:half]
    return text


def build_sections_from_pdf(doc: pymupdf.Document) -> list[dict[str, Any]]:
    raw_toc = doc.get_toc() or []
    sections: list[dict[str, Any]] = []
    for level, title, page in raw_toc:
        cleaned = clean_toc_title(title)
        if level == 2 and page >= 1:
            topic_match = TOPIC_NUM_RE.search(cleaned)
            sections.append(
                {
                    "title": cleaned,
                    "topicNumber": int(topic_match.group(1)) if topic_match else None,
                    "startPage": int(page),
                    "endPage": int(page),
                }
            )
    for idx, sec in enumerate(sections):
        if idx + 1 < len(sections):
            sec["endPage"] = max(sec["startPage"], sections[idx + 1]["startPage"] - 1)
        else:
            sec["endPage"] = len(doc)
    return sections


def _find_section_for_page(sections: list[dict[str, Any]], page: int) -> dict[str, Any] | None:
    best = None
    for sec in sections:
        if sec["startPage"] <= page <= sec["endPage"]:
            return sec
        if sec["startPage"] <= page:
            best = sec
    return best


def _rect_to_norm(rect: pymupdf.Rect, page_rect: pymupdf.Rect) -> dict[str, float]:
    w_tot = max(1.0, float(page_rect.width))
    h_tot = max(1.0, float(page_rect.height))
    x = max(0.0, min(1.0, round(float(rect.x0) / w_tot, 4)))
    y = max(0.0, min(1.0, round(float(rect.y0) / h_tot, 4)))
    w = max(0.0, min(1.0 - x, round(float(rect.width) / w_tot, 4)))
    h = max(0.0, min(1.0 - y, round(float(rect.height) / h_tot, 4)))
    return {"x": x, "y": y, "w": w, "h": h}


def _candidate_phrases_for_card(card: dict[str, Any]) -> list[str]:
    phrases: list[str] = []
    tip_name = (card.get("tipName") or "").strip()
    if tip_name:
        phrases.append(tip_name)
        # Try replacing straight apostrophe with curly apostrophe (common in published PDFs)
        if "'" in tip_name:
            phrases.append(tip_name.replace("'", "\u2019"))
        # Try before em-dash / colon / parentheses
        for sep in ("—", "–", ":", "("):
            if sep in tip_name:
                part = tip_name.split(sep, 1)[0].strip()
                if len(part) >= 4:
                    phrases.append(part)
        # First 3-4 words fallback for multi-line wrapped tip titles
        words = tip_name.split()
        if len(words) >= 4:
            phrases.append(" ".join(words[:4]))
        if len(words) >= 3:
            phrases.append(" ".join(words[:3]))
            phrases.append(" ".join(words[-3:]))
    if card.get("tipNumber"):
        phrases.append(f"Tip {card['tipNumber']}")
    # Deduplicate preserving order
    seen: set[str] = set()
    unique: list[str] = []
    for p in phrases:
        key = p.lower()
        if len(p) >= 3 and key not in seen:
            seen.add(key)
            unique.append(p)
    return unique


def _search_card_in_range(
    doc: pymupdf.Document,
    card: dict[str, Any],
    start_page: int,
    end_page: int,
) -> tuple[int, str, list[dict[str, float]]] | None:
    phrases = _candidate_phrases_for_card(card)
    start = max(1, start_page)
    end = min(len(doc), end_page)

    for phrase in phrases:
        for pno in range(start, end + 1):
            page = doc[pno - 1]
            hits = page.search_for(phrase)
            if hits:
                # Prefer up to 3 rects from the first occurrence
                norms = [_rect_to_norm(r, page.rect) for r in hits[:3] if r.width > 1 and r.height > 1]
                if norms:
                    return pno, phrase, norms
    return None


def _parse_related_topics_in_range(
    doc: pymupdf.Document,
    start_page: int,
    end_page: int,
) -> list[int]:
    topics: list[int] = []
    for pno in range(max(1, start_page), min(len(doc), end_page) + 1):
        text = doc[pno - 1].get_text("text") or ""
        m = RELATED_HEADER_RE.search(text)
        if not m:
            continue
        tail = text[m.end() : m.end() + 900]
        # Stop at next major section / challenges / exercises header
        stop = re.search(r"\n(?:Exercises|Challenges|Topic\s+\d+\.|Chapter\s+\d+)", tail, re.IGNORECASE)
        if stop:
            tail = tail[: stop.start()]
        for tm in TOPIC_NUM_RE.finditer(tail):
            tnum = int(tm.group(1))
            if tnum not in topics:
                topics.append(tnum)
    return topics


def link_track_cards(track_dir: Path, repo_root: Path, generate_hints: bool = False) -> dict[str, int]:
    book_path = track_dir / "book.yaml"
    cards_path = track_dir / "decks" / "cards.json"
    book = load_yaml(book_path)
    validate_book_yaml(book, str(book_path))
    cards_data = load_json(cards_path)
    validate_cards_json(cards_data, str(cards_path))

    pdf_rel = (book.get("localPdf") or "").strip()
    pdf_path = (repo_root / pdf_rel).resolve()
    if not pdf_rel or not pdf_path.exists():
        raise FileNotFoundError(f"Local PDF not found: {pdf_path}")

    chapter_ranges: dict[int, tuple[int, int]] = {}
    for ch in book.get("chapters", []):
        if ch.get("startPage") and ch.get("endPage"):
            chapter_ranges[int(ch["number"])] = (int(ch["startPage"]), int(ch["endPage"]))

    doc = pymupdf.open(pdf_path)
    try:
        sections = build_sections_from_pdf(doc)
        topic_by_num = {s["topicNumber"]: s for s in sections if s["topicNumber"] is not None}

        linked_count = 0
        primary_card_by_topic: dict[int, str] = {}

        # Pass 1: anchor every card to its exact PDF page & line bounding boxes
        for card in cards_data.get("cards", []):
            ch_num = int(card["chapter"])
            ch_start, ch_end = chapter_ranges.get(ch_num, (1, len(doc)))
            search_start = max(25, ch_start - 10) if ch_num == 1 and card.get("tipNumber") in (1, 2) else ch_start
            found = _search_card_in_range(doc, card, search_start, ch_end)
            if not found:
                # Fallback to chapter start page so every card still has a deterministic page link
                sec = _find_section_for_page(sections, ch_start)
                card["pdfAnchor"] = {
                    "page": ch_start,
                    "quote": card["tipName"],
                    "sectionTitle": sec["title"] if sec else f"Chapter {ch_num}",
                }
                continue

            page_num, quote, rects = found
            sec = _find_section_for_page(sections, page_num)
            card["pdfAnchor"] = {
                "page": page_num,
                "quote": quote,
                "sectionTitle": sec["title"] if sec else f"Chapter {ch_num}",
                "rects": rects,
            }
            linked_count += 1
            if sec and sec["topicNumber"] is not None and sec["topicNumber"] not in primary_card_by_topic:
                primary_card_by_topic[sec["topicNumber"]] = card["id"]

        # Pass 2: attach deterministic relatedSections parsed from each Topic's RELATED SECTIONS INCLUDE block
        related_count = 0
        topic_related_cache: dict[int, list[int]] = {}
        for card in cards_data.get("cards", []):
            anchor = card.get("pdfAnchor")
            if not anchor:
                continue
            sec = _find_section_for_page(sections, anchor["page"])
            if not sec or sec["topicNumber"] is None:
                continue
            tnum = sec["topicNumber"]
            if tnum not in topic_related_cache:
                topic_related_cache[tnum] = _parse_related_topics_in_range(doc, sec["startPage"], sec["endPage"])
            rel_list: list[dict[str, Any]] = []
            for rel_tnum in topic_related_cache[tnum]:
                if rel_tnum == tnum:
                    continue
                rel_sec = topic_by_num.get(rel_tnum)
                if not rel_sec:
                    continue
                rel_entry: dict[str, Any] = {
                    "label": rel_sec["title"],
                    "page": rel_sec["startPage"],
                }
                if rel_tnum in primary_card_by_topic:
                    rel_entry["cardId"] = primary_card_by_topic[rel_tnum]
                rel_list.append(rel_entry)
            if rel_list:
                card["relatedSections"] = rel_list
                related_count += 1

        validate_cards_json(cards_data, str(cards_path))
        cards_path.write_text(json.dumps(cards_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        hints_written = 0
        if generate_hints:
            hints_path = track_dir / "reading-hints.json"
            existing_hints: list[dict[str, Any]] = []
            if hints_path.exists():
                existing_hints = load_json(hints_path).get("hints", [])
            by_id = {h["id"]: h for h in existing_hints}
            order = [h["id"] for h in existing_hints]

            for sec in sections:
                if sec["topicNumber"] is None:
                    continue
                # Reader swap hint at the start of every Topic
                swap_id = f"{book['slug']}:swap:topic-{sec['topicNumber']}"
                if swap_id not in by_id:
                    by_id[swap_id] = {
                        "id": swap_id,
                        "page": sec["startPage"],
                        "kind": "swap",
                        "title": f"New Section · {sec['title']}",
                        "body": "Good moment to rotate to the next reader (press R) before starting this topic.",
                        "y": 0.04,
                    }
                    order.append(swap_id)

                # Teach-back stop at the end page of each Topic
                stop_id = f"{book['slug']}:stop:topic-{sec['topicNumber']}"
                if stop_id not in by_id and sec["endPage"] >= sec["startPage"]:
                    by_id[stop_id] = {
                        "id": stop_id,
                        "page": sec["endPage"],
                        "kind": "stop",
                        "title": f"Teach-Back Pause · End of Topic {sec['topicNumber']}",
                        "body": "Pause reading: ask the reader to summarize the main takeaway in English, then check the related flashcard.",
                        "y": 0.88,
                    }
                    order.append(stop_id)

            hints_payload = {"book": book["slug"], "hints": [by_id[i] for i in order]}
            validate_reading_hints_json(hints_payload, str(hints_path))
            hints_path.write_text(json.dumps(hints_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            hints_written = len(hints_payload["hints"])

        return {
            "total_cards": len(cards_data.get("cards", [])),
            "exact_anchors": linked_count,
            "cards_with_related": related_count,
            "hints_total": hints_written,
        }
    finally:
        doc.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministically link flashcards to PDF pages, lines, and related sections.")
    parser.add_argument("--track", type=Path, required=True, help="Path to tracks/<book-slug>")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root path")
    parser.add_argument("--generate-hints", action="store_true", help="Also generate Topic reader-swap and teach-back stop hints")
    args = parser.parse_args()
    stats = link_track_cards(args.track.resolve(), args.root.resolve(), generate_hints=args.generate_hints)
    print(
        f"Linked {stats['exact_anchors']}/{stats['total_cards']} card(s) to exact PDF lines "
        f"({stats['cards_with_related']} with related sections; {stats['hints_total']} reading hints)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
