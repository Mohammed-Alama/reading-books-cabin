from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

import pymupdf

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.schemas import validate_captures_json

# PyMuPDF annotation type codes for highlights, underlines, squigglies, strikeouts, and notes
MARKUP_ANNOT_TYPES = {
    pymupdf.PDF_ANNOT_HIGHLIGHT,
    pymupdf.PDF_ANNOT_UNDERLINE,
    pymupdf.PDF_ANNOT_SQUIGGLY,
    pymupdf.PDF_ANNOT_STRIKE_OUT,
    pymupdf.PDF_ANNOT_TEXT,
    pymupdf.PDF_ANNOT_FREE_TEXT,
}


def parse_page_range(spec: str) -> tuple[int, int]:
    spec = spec.strip()
    if "-" in spec:
        left, right = spec.split("-", 1)
        start, end = int(left), int(right)
    else:
        start = end = int(spec)
    if start < 1 or end < start:
        raise ValueError(f"Invalid page range {spec!r}: expected START or START-END with 1 <= START <= END")
    return start, end


def _normalize_slug(term: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")
    return cleaned or "term"


def _find_surrounding_sentence(page_text: str, term: str) -> str:
    compact = re.sub(r"\s+", " ", page_text).strip()
    if not compact or not term:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", compact)
    term_lower = term.lower()
    for sentence in sentences:
        if term_lower in sentence.lower():
            return sentence.strip()
    idx = compact.lower().find(term_lower)
    if idx == -1:
        return ""
    start = max(0, idx - 80)
    end = min(len(compact), idx + len(term) + 80)
    return compact[start:end].strip()


def _extract_annot_text(page: pymupdf.Page, annot: pymupdf.Annot) -> str:
    vertices = annot.vertices
    if vertices and len(vertices) >= 4:
        chunks: list[str] = []
        for i in range(0, len(vertices) - 3, 4):
            quad = pymupdf.Quad(vertices[i : i + 4])
            piece = page.get_textbox(quad.rect).strip()
            if piece:
                chunks.append(piece)
        joined = re.sub(r"\s+", " ", " ".join(chunks)).strip()
        if joined:
            return joined
    if annot.rect and not annot.rect.is_empty:
        piece = re.sub(r"\s+", " ", page.get_textbox(annot.rect)).strip()
        if piece:
            return piece
    return (annot.info.get("content") or "").strip()


def extract_highlights_from_pdf(
    pdf_path: Path,
    book: str,
    chapter: int,
    page_range: tuple[int, int] | None = None,
) -> list[dict[str, Any]]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"Local PDF not found: {pdf_path}. Place the PDF inside books/ first.")

    doc = pymupdf.open(pdf_path)
    try:
        total_pages = len(doc)
        start_page, end_page = page_range if page_range else (1, total_pages)
        end_page = min(end_page, total_pages)
        now_iso = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

        captures: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        pages_without_text: list[int] = []

        for page_num in range(start_page, end_page + 1):
            page = doc[page_num - 1]
            page_text = page.get_text("text") or ""
            if not page_text.strip():
                pages_without_text.append(page_num)

            annots = list(page.annots() or [])
            for annot in annots:
                if annot.type[0] not in MARKUP_ANNOT_TYPES:
                    continue
                term = _extract_annot_text(page, annot)
                term = re.sub(r"\s+", " ", term).strip(" \t\r\n.,;:!?\"'()[]{}")
                if not term:
                    continue
                cid = f"{book}:p{page_num}:{_normalize_slug(term)}"
                if cid in seen_ids:
                    continue
                seen_ids.add(cid)
                note = (annot.info.get("content") or "").strip()
                if note == term:
                    note = ""
                captures.append(
                    {
                        "id": cid,
                        "term": term,
                        "chapter": chapter,
                        "page": page_num,
                        "contextSentence": _find_surrounding_sentence(page_text, term),
                        "note": note,
                        "capturedAt": now_iso,
                        "source": "pdf-highlight",
                        "status": "new",
                    }
                )

        if not captures and pages_without_text:
            print(
                f"Warning: 0 annotations found and {len(pages_without_text)} page(s) have no selectable text layer.",
                file=sys.stderr,
            )
        return captures
    finally:
        doc.close()


def merge_captures(
    out_path: Path,
    book: str,
    session_id: str,
    new_items: list[dict[str, Any]],
) -> dict[str, Any]:
    existing_items: list[dict[str, Any]] = []
    if out_path.exists():
        loaded = json.loads(out_path.read_text(encoding="utf-8"))
        existing_items = loaded.get("captures", [])

    by_id: dict[str, dict[str, Any]] = {item["id"]: item for item in existing_items}
    order: list[str] = [item["id"] for item in existing_items]

    for item in new_items:
        cid = item["id"]
        if cid not in by_id:
            by_id[cid] = item
            order.append(cid)

    payload = {
        "book": book,
        "sessionId": session_id,
        "captures": [by_id[cid] for cid in order],
    }
    validate_captures_json(payload, str(out_path))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return payload


def extract_toc(pdf_path: Path) -> list[dict[str, Any]]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"Local PDF not found: {pdf_path}")
    doc = pymupdf.open(pdf_path)
    try:
        raw_toc = doc.get_toc() or []
        return [{"level": int(lvl), "title": title.strip(), "page": int(page)} for lvl, title, page in raw_toc]
    finally:
        doc.close()


def extract_pages_text(pdf_path: Path, page_range: tuple[int, int]) -> str:
    if not pdf_path.exists():
        raise FileNotFoundError(f"Local PDF not found: {pdf_path}")
    doc = pymupdf.open(pdf_path)
    try:
        start_page, end_page = page_range
        end_page = min(end_page, len(doc))
        blocks: list[str] = []
        for page_num in range(start_page, end_page + 1):
            text = (doc[page_num - 1].get_text("text") or "").strip()
            blocks.append(f"--- Page {page_num} ---\n{text}")
        return "\n\n".join(blocks)
    finally:
        doc.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract PDF highlights, TOC, or ephemeral page text for Cabin OS.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_hl = sub.add_parser("highlights", help="Extract PDF highlight/underline annotations into captures.json")
    p_hl.add_argument("--pdf", type=Path, required=True)
    p_hl.add_argument("--book", required=True)
    p_hl.add_argument("--chapter", type=int, required=True)
    p_hl.add_argument("--session", required=True)
    p_hl.add_argument("--pages", default=None, help="Optional 1-based page range, e.g. 15-40")
    p_hl.add_argument("--out", type=Path, required=True)

    p_toc = sub.add_parser("toc", help="Print PDF bookmarks/TOC as JSON")
    p_toc.add_argument("--pdf", type=Path, required=True)

    p_pages = sub.add_parser("pages", help="Print clean text for a 1-based page range to stdout")
    p_pages.add_argument("--pdf", type=Path, required=True)
    p_pages.add_argument("--pages", required=True, help="1-based page range, e.g. 20-28")

    args = parser.parse_args()

    try:
        if args.command == "highlights":
            pr = parse_page_range(args.pages) if args.pages else None
            items = extract_highlights_from_pdf(args.pdf, args.book, args.chapter, pr)
            if not items:
                print(f"No highlight/underline annotations found in {args.pdf} (range={args.pages or 'all'}).", file=sys.stderr)
            merged = merge_captures(args.out, args.book, args.session, items)
            print(f"Extracted {len(items)} annotation(s); {len(merged['captures'])} total capture(s) in {args.out}")
        elif args.command == "toc":
            print(json.dumps(extract_toc(args.pdf), indent=2, ensure_ascii=False))
        elif args.command == "pages":
            print(extract_pages_text(args.pdf, parse_page_range(args.pages)))
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
