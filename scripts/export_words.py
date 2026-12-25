from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import html
import io
from pathlib import Path
import re
import sys
from typing import Any

import pymupdf

if str(Path(__file__).resolve().parent.parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.schemas import load_json, load_yaml

CSV_COLUMNS = [
    "Term",
    "Part of Speech",
    "IPA",
    "Syllables",
    "Meaning",
    "Arabic Anchor",
    "Book Context",
    "Note",
    "Chapter",
    "Page",
    "Session",
    "Book",
    "Captured At",
]

FONT_CANDIDATES_SANS = [
    Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    Path("/System/Library/Fonts/SFNS.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]
FONT_CANDIDATES_BOLD = [
    Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
]
FONT_CANDIDATES_UNICODE = [
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/Library/Fonts/Arial Unicode.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]
FONT_CANDIDATES_ARABIC = [
    Path("/System/Library/Fonts/SFArabic.ttf"),
    Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]


def _first_existing(paths: list[Path]) -> Path | None:
    for p in paths:
        if p.exists():
            return p
    return None


def _build_font_archive() -> tuple[pymupdf.Archive | None, str]:
    """Return a PyMuPDF Archive + @font-face CSS supporting Latin, IPA, and Arabic."""
    dirs: set[str] = set()
    css_rules: list[str] = []

    uni = _first_existing(FONT_CANDIDATES_UNICODE)
    sans = _first_existing(FONT_CANDIDATES_SANS) or uni
    bold = _first_existing(FONT_CANDIDATES_BOLD) or sans
    arabic = _first_existing(FONT_CANDIDATES_ARABIC) or uni

    if sans:
        dirs.add(str(sans.parent))
        css_rules.append(f'@font-face {{ font-family: "CabinSans"; font-weight: 400; src: url("{sans.name}"); }}')
    if bold:
        dirs.add(str(bold.parent))
        css_rules.append(f'@font-face {{ font-family: "CabinSans"; font-weight: 700; src: url("{bold.name}"); }}')
    if uni:
        dirs.add(str(uni.parent))
        css_rules.append(f'@font-face {{ font-family: "CabinIPA"; font-weight: 400; src: url("{uni.name}"); }}')
    if arabic:
        dirs.add(str(arabic.parent))
        css_rules.append(f'@font-face {{ font-family: "CabinArabic"; font-weight: 400; src: url("{arabic.name}"); }}')

    if not dirs:
        return None, ""
    return pymupdf.Archive(sorted(dirs)), "\n".join(css_rules)


def _highlight_term_html(sentence: str, term: str) -> str:
    """Escape HTML and emphasize the captured word inside its book context sentence."""
    if not sentence:
        return ""
    clean_term = (term or "").strip()
    if not clean_term:
        return html.escape(sentence)
    pattern = re.compile(re.escape(clean_term), re.IGNORECASE)
    parts: list[str] = []
    last = 0
    for m in pattern.finditer(sentence):
        parts.append(html.escape(sentence[last : m.start()]))
        parts.append(f'<span class="ctx-hit">{html.escape(m.group(0))}</span>')
        last = m.end()
    parts.append(html.escape(sentence[last:]))
    return "".join(parts)


def export_captures_csv(
    captures: list[dict[str, Any]],
    *,
    book_title: str,
    session_id: str = "",
) -> bytes:
    """Export captured words (including dictionary metadata) as UTF-8 BOM CSV bytes."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(CSV_COLUMNS)
    for item in captures:
        writer.writerow(
            [
                item.get("term", ""),
                item.get("partOfSpeech", ""),
                item.get("ipa", ""),
                item.get("syllables", ""),
                item.get("meaning", ""),
                item.get("arabicHint", ""),
                item.get("contextSentence", ""),
                item.get("note", ""),
                item.get("chapter", ""),
                item.get("page", ""),
                item.get("sessionId") or session_id,
                book_title,
                item.get("capturedAt", ""),
            ]
        )
    # UTF-8 BOM so Excel / Google Sheets preserve IPA & Arabic glyphs cleanly
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def _build_pdf_html(
    captures: list[dict[str, Any]],
    *,
    book_title: str,
    book_subtitle: str,
    session_label: str,
    authors: list[str],
    date_label: str,
    font_face_css: str,
) -> tuple[str, str]:
    chapters = sorted({int(c["chapter"]) for c in captures if isinstance(c.get("chapter"), int)})
    pages = sorted({int(c["page"]) for c in captures if isinstance(c.get("page"), int)})
    ch_summary = ", ".join(f"Ch {ch}" for ch in chapters) if chapters else "—"
    page_summary = f"p.{pages[0]}–{pages[-1]}" if len(pages) > 1 else (f"p.{pages[0]}" if pages else "—")
    with_def = sum(1 for c in captures if (c.get("meaning") or "").strip())

    css = f"""
    {font_face_css}
    body {{
      font-family: "CabinSans", "CabinIPA", sans-serif;
      color: #1f2328;
      font-size: 9.8pt;
      line-height: 1.45;
      margin: 0;
      padding: 0;
    }}
    .stats-table {{
      width: 100%;
      border-collapse: separate;
      border-spacing: 6pt 0;
      margin: 0 -6pt 14pt -6pt;
    }}
    .stat-cell {{
      background-color: #f8fafc;
      border: 1pt solid #e2e8f0;
      padding: 8pt 10pt;
      width: 25%;
      vertical-align: top;
    }}
    .stat-label {{
      font-size: 7pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6pt;
      color: #64748b;
      margin-bottom: 2pt;
    }}
    .stat-value {{
      font-size: 11.5pt;
      font-weight: 700;
      color: #0f172a;
    }}
    .tip-strip {{
      background-color: #fffbeb;
      border: 1pt solid #fde68a;
      border-left: 3.5pt solid #f59e0b;
      padding: 7pt 10pt;
      margin-bottom: 14pt;
      font-size: 8.6pt;
      color: #78350f;
    }}
    .word-card {{
      border: 1pt solid #e2e8f0;
      border-left: 3.5pt solid #f59e0b;
      background-color: #ffffff;
      padding: 10pt 12pt;
      margin-bottom: 10pt;
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    .card-header-table {{
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 6pt;
    }}
    .card-header-left {{
      vertical-align: baseline;
    }}
    .card-header-right {{
      text-align: right;
      vertical-align: baseline;
      white-space: nowrap;
    }}
    .idx-pill {{
      font-size: 7.5pt;
      font-weight: 700;
      color: #92400e;
      background-color: #fef3c7;
      padding: 1.5pt 5pt;
    }}
    .term-text {{
      font-size: 13.5pt;
      font-weight: 700;
      color: #0f172a;
    }}
    .pos-pill {{
      font-size: 7.5pt;
      font-weight: 700;
      color: #0f766e;
      background-color: #ccfbf1;
      padding: 1.5pt 5.5pt;
    }}
    .ipa-text {{
      font-family: "CabinIPA", "CabinSans", sans-serif;
      font-size: 9.5pt;
      color: #0d9488;
      margin-top: 2pt;
    }}
    .syllables-text {{
      font-size: 8.5pt;
      color: #64748b;
    }}
    .loc-pill {{
      font-size: 7.5pt;
      font-weight: 700;
      color: #334155;
      background-color: #f1f5f9;
      padding: 2pt 6pt;
    }}
    .meaning-box {{
      background-color: #f8fafc;
      border: 0.8pt solid #e2e8f0;
      padding: 6.5pt 9pt;
      margin-top: 5pt;
      margin-bottom: 6pt;
      font-size: 9.4pt;
      color: #1e293b;
    }}
    .meaning-label {{
      font-size: 7pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5pt;
      color: #64748b;
      margin-bottom: 2pt;
    }}
    .arabic-line {{
      font-family: "CabinArabic", "CabinIPA", sans-serif;
      font-size: 9.5pt;
      color: #0f766e;
      margin-top: 4pt;
      direction: rtl;
      text-align: right;
    }}
    .ctx-quote {{
      border-left: 2.2pt solid #94a3b8;
      padding-left: 8pt;
      margin: 5pt 0 0 0;
      font-size: 8.8pt;
      font-style: italic;
      color: #475569;
    }}
    .ctx-hit {{
      font-weight: 700;
      font-style: normal;
      color: #b45309;
      background-color: #fef3c7;
    }}
    .note-box {{
      margin-top: 6pt;
      padding: 5pt 8pt;
      background-color: #f0fdfa;
      border: 0.8pt solid #99f6e4;
      font-size: 8.5pt;
      color: #115e59;
    }}
    .empty-state {{
      border: 1pt dashed #cbd5e1;
      background-color: #f8fafc;
      padding: 24pt;
      text-align: center;
      color: #64748b;
      font-size: 10pt;
    }}
    """

    cards_html: list[str] = []
    if not captures:
        cards_html.append(
            '<div class="empty-state"><b>No words captured in this selection yet.</b><br/>'
            'Click any word while reading in the Cabin Live Reader and press Enter to save its IPA, part of speech, meaning, and book sentence.</div>'
        )
    else:
        for idx, item in enumerate(captures, start=1):
            term = html.escape(str(item.get("term") or ""))
            pos = html.escape(str(item.get("partOfSpeech") or "").strip())
            ipa = html.escape(str(item.get("ipa") or "").strip())
            syllables = html.escape(str(item.get("syllables") or "").strip())
            meaning = html.escape(str(item.get("meaning") or "").strip())
            arabic = html.escape(str(item.get("arabicHint") or "").strip())
            context = _highlight_term_html(str(item.get("contextSentence") or "").strip(), str(item.get("term") or ""))
            note = html.escape(str(item.get("note") or "").strip())
            chapter = item.get("chapter")
            page = item.get("page")
            loc_parts = []
            if chapter:
                loc_parts.append(f"Ch {chapter}")
            if page:
                loc_parts.append(f"p.{page}")
            loc_label = " · ".join(loc_parts) or "Book"

            pos_html = f'&nbsp;&nbsp;<span class="pos-pill">{pos}</span>' if pos else ""
            ipa_bits: list[str] = []
            if ipa:
                ipa_bits.append(f'<span class="ipa-text">{ipa}</span>')
            if syllables:
                ipa_bits.append(f'<span class="syllables-text">&nbsp;·&nbsp;{syllables}</span>')
            ipa_row = f'<div style="margin-top: 2pt;">{"".join(ipa_bits)}</div>' if ipa_bits else ""

            meaning_inner = meaning if meaning else '<span style="color:#94a3b8; font-style:italic;">No dictionary definition saved (captured offline or idiom).</span>'
            arabic_html = f'<div class="arabic-line" dir="rtl">{arabic}</div>' if arabic else ""
            meaning_block = (
                f'<div class="meaning-box">'
                f'<div class="meaning-label">Meaning</div>'
                f'<div>{meaning_inner}</div>'
                f'{arabic_html}'
                f'</div>'
            )

            ctx_block = f'<div class="ctx-quote">“{context}”</div>' if context else ""
            note_block = f'<div class="note-box"><b>Note:</b> {note}</div>' if note else ""

            cards_html.append(
                f"""
                <div class="word-card">
                  <table class="card-header-table">
                    <tr>
                      <td class="card-header-left">
                        <span class="idx-pill">#{idx:02d}</span>&nbsp;
                        <span class="term-text">{term}</span>{pos_html}
                        {ipa_row}
                      </td>
                      <td class="card-header-right">
                        <span class="loc-pill">{html.escape(loc_label)}</span>
                      </td>
                    </tr>
                  </table>
                  {meaning_block}
                  {ctx_block}
                  {note_block}
                </div>
                """
            )

    body_html = f"""
    <html>
      <body>
        <table class="stats-table">
          <tr>
            <td class="stat-cell">
              <div class="stat-label">Words Captured</div>
              <div class="stat-value">{len(captures)}</div>
            </td>
            <td class="stat-cell">
              <div class="stat-label">With Definitions</div>
              <div class="stat-value">{with_def} / {len(captures)}</div>
            </td>
            <td class="stat-cell">
              <div class="stat-label">Chapters</div>
              <div class="stat-value">{html.escape(ch_summary)}</div>
            </td>
            <td class="stat-cell">
              <div class="stat-label">Pages</div>
              <div class="stat-value">{html.escape(page_summary)}</div>
            </td>
          </tr>
        </table>
        <div class="tip-strip">
          <b>Fluency Practice Tip:</b> Say each word aloud twice using the IPA guide, read the book quote in context, and try using 2 words in your next standup or code review.
        </div>
        {"".join(cards_html)}
      </body>
    </html>
    """
    return body_html, css


def _draw_hero_header(
    page: pymupdf.Page,
    *,
    book_title: str,
    book_subtitle: str,
    session_label: str,
    authors: list[str],
    date_label: str,
    word_count: int,
) -> None:
    """Draw a crisp JetBrains-inspired dark slate editorial banner at the top of page 1."""
    w = page.rect.width
    banner_h = 112
    # Deep slate backdrop (#16171a)
    page.draw_rect(pymupdf.Rect(0, 0, w, banner_h), color=None, fill=(0.086, 0.090, 0.102))
    # Signature top amber accent bar (#f59e0b)
    page.draw_rect(pymupdf.Rect(0, 0, w, 4.5), color=None, fill=(0.961, 0.620, 0.043))
    # Subtle teal highlight strip at bottom of banner (#14b8a6)
    page.draw_rect(pymupdf.Rect(0, banner_h - 1.5, w, banner_h), color=None, fill=(0.078, 0.722, 0.651))

    # Eyebrow
    page.insert_text(
        (42, 26),
        "READING TECH BOOKS  ·  ENGLISH VOCABULARY STUDY SHEET",
        fontsize=8,
        fontname="hebo",
        color=(0.961, 0.620, 0.043),
    )
    # Book Title
    title_display = book_title if len(book_title) <= 58 else book_title[:55] + "..."
    page.insert_text(
        (42, 54),
        title_display,
        fontsize=20,
        fontname="hebo",
        color=(0.98, 0.98, 0.99),
    )
    # Subtitle / Authors
    sub_parts = [p for p in [book_subtitle, ", ".join(authors) if authors else ""] if p]
    sub_line = " — ".join(sub_parts)
    if sub_line:
        if len(sub_line) > 88:
            sub_line = sub_line[:85] + "..."
        page.insert_text(
            (42, 72),
            sub_line,
            fontsize=9.5,
            fontname="helv",
            color=(0.74, 0.77, 0.82),
        )

    # Metadata chips along bottom of banner
    meta_text = f"Session: {session_label}   |   {word_count} Word{'s' if word_count != 1 else ''}   |   Exported {date_label}"
    page.insert_text(
        (42, 95),
        meta_text,
        fontsize=8.5,
        fontname="helv",
        color=(0.37, 0.83, 0.75),
    )


def _draw_running_chrome(
    page: pymupdf.Page,
    *,
    page_num: int,
    total_pages: int,
    book_title: str,
    session_label: str,
) -> None:
    w = page.rect.width
    h = page.rect.height
    # Continuation slim top bar on pages 2+
    if page_num > 1:
        page.draw_rect(pymupdf.Rect(0, 0, w, 3.5), color=None, fill=(0.961, 0.620, 0.043))
        page.insert_text(
            (42, 25),
            f"{book_title}  ·  Vocabulary Study Sheet ({session_label})",
            fontsize=8,
            fontname="helv",
            color=(0.45, 0.50, 0.56),
        )
        page.draw_line(pymupdf.Point(42, 32), pymupdf.Point(w - 42, 32), color=(0.89, 0.91, 0.94), width=0.6)

    # Clean footer on every page
    footer_y = h - 26
    page.draw_line(pymupdf.Point(42, footer_y - 10), pymupdf.Point(w - 42, footer_y - 10), color=(0.89, 0.91, 0.94), width=0.6)
    page.insert_text(
        (42, footer_y),
        f"Reading Tech Books Cabin  ·  {book_title}  ·  {session_label}",
        fontsize=7.8,
        fontname="helv",
        color=(0.45, 0.50, 0.56),
    )
    right_text = f"Page {page_num} of {total_pages}"
    tw = pymupdf.get_text_length(right_text, fontname="hebo", fontsize=7.8)
    page.insert_text(
        (w - 42 - tw, footer_y),
        right_text,
        fontsize=7.8,
        fontname="hebo",
        color=(0.30, 0.35, 0.42),
    )


def export_captures_pdf(
    captures: list[dict[str, Any]],
    *,
    book_title: str,
    book_subtitle: str = "",
    session_label: str = "Session",
    authors: list[str] | None = None,
    generated_at: str | None = None,
) -> bytes:
    """Render a print-ready, editorial A4 PDF study sheet of captured words."""
    date_label = generated_at or datetime.now(timezone.utc).astimezone().strftime("%b %d, %Y")
    archive, font_css = _build_font_archive()
    body_html, css = _build_pdf_html(
        captures,
        book_title=book_title,
        book_subtitle=book_subtitle,
        session_label=session_label,
        authors=authors or [],
        date_label=date_label,
        font_face_css=font_css,
    )

    mediabox = pymupdf.paper_rect("a4")
    story = pymupdf.Story(html=body_html, user_css=css, archive=archive)

    buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(buf)
    page_idx = 0
    more = 1
    while more:
        page_idx += 1
        top_margin = 128 if page_idx == 1 else 46
        where = pymupdf.Rect(42, top_margin, mediabox.width - 42, mediabox.height - 46)
        dev = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
    writer.close()

    # Second pass: stamp crisp vector hero banner on page 1 and running headers/footers on all pages
    doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    try:
        total_pages = len(doc)
        for i, page in enumerate(doc, start=1):
            if i == 1:
                _draw_hero_header(
                    page,
                    book_title=book_title,
                    book_subtitle=book_subtitle,
                    session_label=session_label,
                    authors=authors or [],
                    date_label=date_label,
                    word_count=len(captures),
                )
            _draw_running_chrome(
                page,
                page_num=i,
                total_pages=total_pages,
                book_title=book_title,
                session_label=session_label,
            )
        doc.set_metadata(
            {
                "title": f"{book_title} — Vocabulary Study Sheet ({session_label})",
                "author": "Reading Tech Books Cabin",
                "subject": "Captured English Vocabulary with IPA, Meanings, and Book Context",
                "creator": "Cabin OS Live Reader",
            }
        )
        try:
            doc.subset_fonts()
        except Exception:
            pass
        return doc.tobytes(garbage=4, deflate=True)
    finally:
        doc.close()


def collect_track_captures(track_dir: Path, session_id: str | None = None) -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    book = load_yaml(track_dir / "book.yaml")
    sessions_dir = track_dir / "sessions"
    captures: list[dict[str, Any]] = []

    if session_id:
        cap_file = sessions_dir / session_id / "captures.json"
        if cap_file.exists():
            data = load_json(cap_file)
            for item in data.get("captures", []):
                entry = dict(item)
                entry.setdefault("sessionId", session_id)
                captures.append(entry)
        label = session_id
    else:
        if sessions_dir.exists():
            for sdir in sorted(p for p in sessions_dir.iterdir() if p.is_dir()):
                cap_file = sdir / "captures.json"
                if not cap_file.exists():
                    continue
                data = load_json(cap_file)
                for item in data.get("captures", []):
                    entry = dict(item)
                    entry.setdefault("sessionId", sdir.name)
                    captures.append(entry)
        captures.sort(key=lambda c: (int(c.get("chapter") or 0), int(c.get("page") or 0), str(c.get("term") or "").lower()))
        label = "All Sessions"
    return book, captures, label


def main() -> int:
    parser = argparse.ArgumentParser(description="Export captured vocabulary words to a styled PDF and UTF-8 CSV.")
    parser.add_argument("--track", required=True, type=Path, help="Path to tracks/<book-slug>")
    parser.add_argument("--session", default=None, help="Optional session ID (omit to export all sessions in the track)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory for exported files (default: track vocab/exports)")
    args = parser.parse_args()

    track_dir = args.track.resolve()
    book, captures, label = collect_track_captures(track_dir, session_id=args.session)
    slug = book["slug"]
    suffix = args.session if args.session else "all-words"
    out_dir = (args.out_dir or (track_dir / "vocab" / "exports")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_bytes = export_captures_csv(captures, book_title=book["title"], session_id=label)
    pdf_bytes = export_captures_pdf(
        captures,
        book_title=book["title"],
        book_subtitle=book.get("subtitle", ""),
        session_label=label,
        authors=book.get("authors", []),
    )

    csv_path = out_dir / f"{slug}-{suffix}-words.csv"
    pdf_path = out_dir / f"{slug}-{suffix}-words.pdf"
    csv_path.write_bytes(csv_bytes)
    pdf_path.write_bytes(pdf_bytes)
    print(f"Exported {len(captures)} word(s) to:\n  PDF: {pdf_path}\n  CSV: {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
