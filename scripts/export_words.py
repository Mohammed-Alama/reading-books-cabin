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
    "In Software",
    "Arabic Anchor",
    "Book Context",
    "Note",
    "Chapter",
    "Page",
    "Session",
    "Book",
    "Session Readers",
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


def build_cloze_items(captures: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build deterministic fill-in-the-blank (Cloze) prompts from captured words and their book sentences."""
    items: list[dict[str, Any]] = []
    seen_terms: set[str] = set()
    for cap in captures:
        term = str(cap.get("term") or "").strip()
        if not term or term.lower() in seen_terms:
            continue
        sentence = str(cap.get("contextSentence") or cap.get("bookContext") or "").strip()
        pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE) if re.match(r"^[A-Za-z0-9]", term) else re.compile(re.escape(term), re.IGNORECASE)
        if sentence and pattern.search(sentence):
            blanked = pattern.sub("____________", sentence, count=1)
        else:
            meaning = str(cap.get("meaning") or cap.get("simpleMeaning") or "").strip()
            if not meaning:
                continue
            blanked = f"Definition prompt: {meaning} → ____________"
        seen_terms.add(term.lower())
        items.append(
            {
                "term": term,
                "blanked": blanked,
                "partOfSpeech": str(cap.get("partOfSpeech") or "").strip(),
                "arabicHint": str(cap.get("arabicHint") or "").strip(),
                "ipa": str(cap.get("ipa") or "").strip(),
                "firstLetter": term[0].upper(),
                "length": len(term),
                "page": cap.get("page"),
                "chapter": cap.get("chapter"),
            }
        )
    return items


def export_captures_csv(
    captures: list[dict[str, Any]],
    *,
    book_title: str,
    session_id: str = "",
    readers: list[str] | None = None,
) -> bytes:
    """Export captured words (including dictionary metadata and session readers) as UTF-8 BOM CSV bytes."""
    readers_str = " · ".join(r.strip() for r in (readers or []) if r and r.strip())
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
                item.get("techMeaning", ""),
                item.get("arabicHint", ""),
                item.get("contextSentence", ""),
                item.get("note", ""),
                item.get("chapter", ""),
                item.get("page", ""),
                item.get("sessionId") or session_id,
                book_title,
                readers_str,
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
    cards: list[dict[str, Any]] | None = None,
    readers: list[str] | None = None,
    notes: list[dict[str, Any]] | None = None,
    include_cloze: bool = False,
) -> tuple[str, str, str, str]:
    cards_list = list(cards or [])
    readers_list = [r.strip() for r in (readers or []) if r and r.strip()]
    notes_list = list(notes or [])
    chapters_set = {int(c["chapter"]) for c in captures if isinstance(c.get("chapter"), int)}
    chapters_set.update(int(c["chapter"]) for c in cards_list if isinstance(c.get("chapter"), int))
    chapters = sorted(chapters_set)
    pages_set = {int(c["page"]) for c in captures if isinstance(c.get("page"), int)}
    pages_set.update(
        int(c["pdfAnchor"]["page"])
        for c in cards_list
        if isinstance(c.get("pdfAnchor"), dict) and isinstance(c["pdfAnchor"].get("page"), int)
    )
    pages = sorted(pages_set)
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
    .readers-box {{
      background-color: #f0fdfa;
      border: 1pt solid #99f6e4;
      border-left: 3.5pt solid #0d9488;
      padding: 8pt 10pt;
      margin-bottom: 12pt;
    }}
    .readers-title {{
      font-size: 7.4pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6pt;
      color: #0f766e;
      margin-bottom: 4pt;
    }}
    .readers-sub {{
      font-size: 8.2pt;
      color: #334155;
      margin-bottom: 5pt;
    }}
    .reader-pill {{
      display: inline;
      background-color: #ffffff;
      border: 0.8pt solid #5eead4;
      color: #0f172a;
      font-size: 8.6pt;
      font-weight: 700;
      padding: 2pt 7pt;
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
    .tech-box {{
      margin-top: 5pt;
      padding: 5.5pt 8.5pt;
      background-color: #eef2ff;
      border: 0.8pt solid #c7d2fe;
      border-left: 2.5pt solid #4f46e5;
      font-size: 8.7pt;
      color: #312e81;
    }}
    .empty-state {{
      border: 1pt dashed #cbd5e1;
      background-color: #f8fafc;
      padding: 24pt;
      text-align: center;
      color: #64748b;
      font-size: 10pt;
    }}
    .section-banner {{
      border-bottom: 1.5pt solid #e2e8f0;
      padding-bottom: 4pt;
      margin: 12pt 0 10pt 0;
    }}
    .section-eyebrow {{
      font-size: 7.2pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.8pt;
      color: #0d9488;
    }}
    .section-title {{
      font-size: 13pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 1pt;
    }}
    .flashcard-item {{
      border: 1pt solid #e2e8f0;
      border-left: 3.5pt solid #0d9488;
      background-color: #ffffff;
      padding: 10pt 12pt;
      margin-bottom: 10pt;
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    .fc-badge {{
      font-size: 7.2pt;
      font-weight: 700;
      color: #0f766e;
      background-color: #ccfbf1;
      padding: 1.5pt 5.5pt;
    }}
    .fc-tip-name {{
      font-size: 9pt;
      font-weight: 700;
      color: #475569;
    }}
    .fc-question {{
      font-size: 10.6pt;
      font-weight: 700;
      color: #0f172a;
      margin: 5pt 0 6pt 0;
    }}
    .fc-answer-box {{
      background-color: #f8fafc;
      border: 0.8pt solid #e2e8f0;
      padding: 6.5pt 9pt;
      margin-bottom: 6pt;
      font-size: 9.2pt;
      color: #1e293b;
    }}
    .fc-discuss-box {{
      background-color: #f0fdfa;
      border: 0.8pt solid #99f6e4;
      padding: 5.5pt 8.5pt;
      font-size: 8.6pt;
      color: #115e59;
    }}
    .fc-related-row {{
      margin-top: 6pt;
      font-size: 7.8pt;
      color: #475569;
    }}
    .fc-rel-pill {{
      background-color: #f1f5f9;
      border: 0.6pt solid #cbd5e1;
      padding: 1pt 5pt;
      color: #334155;
    }}
    .notes-box {{
      background-color: #f5f3ff;
      border: 1pt solid #ddd6fe;
      border-left: 3.5pt solid #7c3aed;
      padding: 8pt 10pt;
      margin-bottom: 12pt;
    }}
    .notes-title {{
      font-size: 7.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6pt;
      color: #5b21b6;
      margin-bottom: 5pt;
    }}
    .note-row {{
      font-size: 8.6pt;
      color: #1e293b;
      margin-bottom: 4pt;
    }}
    .note-badge-q {{
      font-size: 7pt;
      font-weight: 700;
      color: #9a3412;
      background-color: #ffedd5;
      padding: 1pt 5pt;
    }}
    .note-badge-i {{
      font-size: 7pt;
      font-weight: 700;
      color: #065f46;
      background-color: #d1fae5;
      padding: 1pt 5pt;
    }}
    .cloze-bank {{
      background-color: #f8fafc;
      border: 1pt solid #cbd5e1;
      border-left: 3.5pt solid #6366f1;
      padding: 8pt 10pt;
      margin-bottom: 12pt;
    }}
    .cloze-bank-title {{
      font-size: 7.4pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.6pt;
      color: #4338ca;
      margin-bottom: 5pt;
    }}
    .cloze-pill {{
      display: inline;
      background-color: #eef2ff;
      border: 0.8pt solid #a5b4fc;
      color: #1e1b4b;
      font-size: 8.8pt;
      font-weight: 700;
      padding: 2pt 7pt;
    }}
    .cloze-item {{
      border: 1pt solid #e2e8f0;
      border-left: 3pt solid #6366f1;
      background-color: #ffffff;
      padding: 8pt 11pt;
      margin-bottom: 8pt;
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    .cloze-sentence {{
      font-size: 9.6pt;
      color: #0f172a;
      margin-bottom: 4pt;
    }}
    .cloze-hint {{
      font-size: 8pt;
      color: #64748b;
    }}
    .cloze-key {{
      margin-top: 14pt;
      padding: 7pt 10pt;
      background-color: #f1f5f9;
      border: 0.8pt dashed #94a3b8;
      font-size: 8pt;
      color: #475569;
    }}
    """

    cards_html: list[str] = []
    if not captures and not cards_list:
        cards_html.append(
            '<div class="empty-state"><b>No words captured in this selection yet.</b><br/>'
            'Click any word while reading in the Cabin Live Reader and press Enter to save its IPA, part of speech, meaning, and book sentence.</div>'
        )
    elif captures:
        if cards_list:
            cards_html.append(
                f'<div class="section-banner"><div class="section-eyebrow">Part 1 · English Fluency</div>'
                f'<div class="section-title">Captured Vocabulary ({len(captures)})</div></div>'
            )
        for idx, item in enumerate(captures, start=1):
            term = html.escape(str(item.get("term") or ""))
            pos = html.escape(str(item.get("partOfSpeech") or "").strip())
            ipa = html.escape(str(item.get("ipa") or "").strip())
            syllables = html.escape(str(item.get("syllables") or "").strip())
            meaning = html.escape(str(item.get("meaning") or "").strip())
            tech_meaning = html.escape(str(item.get("techMeaning") or "").strip())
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

            tech_block = f'<div class="tech-box"><b>In Software Engineering:</b> {tech_meaning}</div>' if tech_meaning else ""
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
                  {tech_block}
                  {ctx_block}
                  {note_block}
                </div>
                """
            )

    flashcards_html: list[str] = []
    if cards_list:
        part_label = "Part 2 · Technical Comprehension" if captures else "Technical Comprehension"
        flashcards_html.append(
            f'<div class="section-banner"><div class="section-eyebrow">{part_label}</div>'
            f'<div class="section-title">Flashcards &amp; Teach-Back Prompts ({len(cards_list)})</div></div>'
        )
        for idx, fc in enumerate(cards_list, start=1):
            tip_num = fc.get("tipNumber")
            ch = fc.get("chapter")
            style = str(fc.get("cardStyle") or "concept").upper()
            badge_parts = []
            if tip_num:
                badge_parts.append(f"TIP {tip_num}")
            if ch:
                badge_parts.append(f"CH {ch}")
            badge_parts.append(style)
            badge_text = " · ".join(badge_parts)
            tip_name = html.escape(str(fc.get("tipName") or "").strip())
            question = html.escape(str(fc.get("question") or "").strip())
            answer = html.escape(str(fc.get("answer") or "").strip())
            discussion = html.escape(str(fc.get("discussion") or "").strip())

            anchor = fc.get("pdfAnchor") if isinstance(fc.get("pdfAnchor"), dict) else None
            loc_str = ""
            if anchor and anchor.get("page"):
                sec_t = str(anchor.get("sectionTitle") or "").strip()
                loc_str = f"p.{anchor['page']}" + (f" · {sec_t}" if sec_t else "")
            elif fc.get("sourceRef"):
                loc_str = str(fc["sourceRef"])
            if len(loc_str) > 36:
                loc_str = loc_str[:33] + "..."

            related = fc.get("relatedSections") if isinstance(fc.get("relatedSections"), list) else []
            rel_html = ""
            if related:
                pills = " &nbsp; ".join(
                    f'<span class="fc-rel-pill">{html.escape(str(r.get("label") or ""))} (p.{r.get("page")})</span>'
                    for r in related[:4]
                    if r.get("label")
                )
                if pills:
                    rel_html = f'<div class="fc-related-row"><b>Connected:</b> &nbsp;{pills}</div>'

            disc_html = (
                f'<div class="fc-discuss-box"><b>Teach-Back / Discussion:</b> {discussion}</div>'
                if discussion
                else ""
            )

            flashcards_html.append(
                f"""
                <div class="flashcard-item">
                  <table class="card-header-table">
                    <tr>
                      <td class="card-header-left">
                        <span class="idx-pill">#{idx:02d}</span>&nbsp;
                        <span class="fc-badge">{html.escape(badge_text)}</span>
                        {f'&nbsp;&nbsp;<span class="fc-tip-name">{tip_name}</span>' if tip_name else ''}
                      </td>
                      <td class="card-header-right">
                        {f'<span class="loc-pill">{html.escape(loc_str)}</span>' if loc_str else ''}
                      </td>
                    </tr>
                  </table>
                  <div class="fc-question">{question}</div>
                  <div class="fc-answer-box">
                    <div class="meaning-label">Key Principle / Answer</div>
                    <div>{answer}</div>
                  </div>
                  {disc_html}
                  {rel_html}
                </div>
                """
            )

    second_stat_label = "Flashcards Included" if cards_list else "With Definitions"
    second_stat_val = f"{len(cards_list)}" if cards_list else f"{with_def} / {len(captures)}"
    tip_text = (
        "<b>Study Pack Guide:</b> Review each English word aloud using the IPA &amp; Arabic anchor, then test yourself on the chapter flashcards and teach-back prompts without peeking at the answers."
        if cards_list
        else "<b>Fluency Practice Tip:</b> Say each word aloud twice using the IPA guide, read the book quote in context, and try using 2 words in your next standup or code review."
    )

    readers_html = ""
    if readers_list:
        pills = " &nbsp; ".join(f'<span class="reader-pill">{html.escape(name)}</span>' for name in readers_list)
        readers_html = (
            f'<div class="readers-box">'
            f'<div class="readers-title">Session Readers &amp; Contributors ({len(readers_list)})</div>'
            f'<div class="readers-sub">Special thanks to everyone who read aloud and shared insights in this session:</div>'
            f'<div>{pills}</div>'
            f'</div>'
        )

    notes_html = ""
    if notes_list:
        note_rows: list[str] = []
        for n in notes_list:
            is_q = n.get("kind") == "question"
            badge = '<span class="note-badge-q">QUESTION</span>' if is_q else '<span class="note-badge-i">AHA-MOMENT</span>'
            loc = f"Ch {n.get('chapter')} · p.{n.get('page')}" if n.get("chapter") else f"p.{n.get('page')}"
            status_txt = " (Resolved)" if n.get("resolved") else ""
            note_rows.append(
                f'<div class="note-row">{badge} &nbsp;<b>{html.escape(str(n.get("text") or ""))}</b> '
                f'<span class="cloze-hint">[{html.escape(loc)}{status_txt}]</span></div>'
            )
        notes_html = (
            f'<div class="notes-box">'
            f'<div class="notes-title">Session Questions &amp; Key Insights ({len(notes_list)})</div>'
            f'{"".join(note_rows)}'
            f'</div>'
        )

    cloze_items = build_cloze_items(captures) if include_cloze else []
    part3_html = ""
    if cloze_items:
        part_num = 3 if (captures and cards_list) else 2
        bank_terms = sorted((c["term"] for c in cloze_items), key=lambda s: s.lower())
        bank_pills = " &nbsp; ".join(f'<span class="cloze-pill">{html.escape(t)}</span>' for t in bank_terms)
        q_blocks: list[str] = []
        key_parts: list[str] = []
        for idx, ci in enumerate(cloze_items, start=1):
            hint_bits = []
            if ci["partOfSpeech"]:
                hint_bits.append(ci["partOfSpeech"])
            hint_bits.append(f'starts with "{ci["firstLetter"]}" ({ci["length"]} letters)')
            if ci["page"]:
                hint_bits.append(f'p.{ci["page"]}')
            ar_bit = f' · <span class="arabic-text" dir="rtl">{html.escape(ci["arabicHint"])}</span>' if ci["arabicHint"] else ""
            q_blocks.append(
                f'<div class="cloze-item">'
                f'<div class="cloze-sentence"><b>{idx}.</b> {html.escape(ci["blanked"])}</div>'
                f'<div class="cloze-hint">Hint: {html.escape(" · ".join(hint_bits))}{ar_bit}</div>'
                f'</div>'
            )
            key_parts.append(f'<b>{idx}.</b> {html.escape(ci["term"])}')
        part3_html = (
            f'<html><body>'
            f'<div class="section-banner"><div class="section-eyebrow">Part {part_num} · Active Recall Quiz</div>'
            f'<div class="section-title">Fill-in-the-Blank Practice Worksheet ({len(cloze_items)})</div></div>'
            f'<div class="cloze-bank"><div class="cloze-bank-title">Word Bank</div><div>{bank_pills}</div></div>'
            f'{"".join(q_blocks)}'
            f'<div class="cloze-key"><b>Answer Key:</b> &nbsp;{" &nbsp;|&nbsp; ".join(key_parts)}</div>'
            f'</body></html>'
        )

    part1_html = f"""
    <html>
      <body>
        <table class="stats-table">
          <tr>
            <td class="stat-cell">
              <div class="stat-label">Words Captured</div>
              <div class="stat-value">{len(captures)}</div>
            </td>
            <td class="stat-cell">
              <div class="stat-label">{second_stat_label}</div>
              <div class="stat-value">{second_stat_val}</div>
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
        {readers_html}
        {notes_html}
        <div class="tip-strip">
          {tip_text}
        </div>
        {"".join(cards_html)}
        {"" if captures else "".join(flashcards_html)}
      </body>
    </html>
    """
    part2_html = (
        f"<html><body>{''.join(flashcards_html)}</body></html>"
        if (captures and flashcards_html)
        else ""
    )
    return part1_html, part2_html, part3_html, css


def _draw_hero_header(
    page: pymupdf.Page,
    *,
    book_title: str,
    book_subtitle: str,
    session_label: str,
    authors: list[str],
    date_label: str,
    word_count: int,
    card_count: int = 0,
    reader_count: int = 0,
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
    eyebrow = (
        "READING TECH BOOKS  ·  STUDY PACK (VOCABULARY + FLASHCARDS)"
        if card_count > 0
        else "READING TECH BOOKS  ·  ENGLISH VOCABULARY STUDY SHEET"
    )
    page.insert_text(
        (42, 26),
        eyebrow,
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
    meta_bits = [f"Session: {session_label}", f"{word_count} Word{'s' if word_count != 1 else ''}"]
    if card_count > 0:
        meta_bits.append(f"{card_count} Flashcard{'s' if card_count != 1 else ''}")
    if reader_count > 0:
        meta_bits.append(f"{reader_count} Reader{'s' if reader_count != 1 else ''}")
    meta_bits.append(f"Exported {date_label}")
    meta_text = "   |   ".join(meta_bits)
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
    cards: list[dict[str, Any]] | None = None,
    readers: list[str] | None = None,
    notes: list[dict[str, Any]] | None = None,
    include_cloze: bool = False,
) -> bytes:
    """Render a print-ready, editorial A4 PDF study sheet of captured words (and optional flashcards, cloze quiz, notes & readers)."""
    cards_list = list(cards or [])
    readers_list = [r.strip() for r in (readers or []) if r and r.strip()]
    notes_list = list(notes or [])
    date_label = generated_at or datetime.now(timezone.utc).astimezone().strftime("%b %d, %Y")
    archive, font_css = _build_font_archive()
    part1_html, part2_html, part3_html, css = _build_pdf_html(
        captures,
        book_title=book_title,
        book_subtitle=book_subtitle,
        session_label=session_label,
        authors=authors or [],
        date_label=date_label,
        font_face_css=font_css,
        cards=cards_list,
        readers=readers_list,
        notes=notes_list,
        include_cloze=include_cloze,
    )

    mediabox = pymupdf.paper_rect("a4")
    buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(buf)
    page_idx = 0

    for section_html in [h for h in (part1_html, part2_html, part3_html) if h]:
        story = pymupdf.Story(html=section_html, user_css=css, archive=archive)
        more = 1
        guard = 0
        while more and guard < 200:
            guard += 1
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
                    card_count=len(cards_list),
                    reader_count=len(readers_list),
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


def select_track_cards_for_export(
    track_dir: Path,
    *,
    captures: list[dict[str, Any]],
    session_id: str | None = None,
    chapter: int | None = None,
    book: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Select flashcards matching the requested chapter, session chapters, or entire book."""
    cards_path = track_dir / "decks" / "cards.json"
    if not cards_path.exists():
        return []
    all_cards = list(load_json(cards_path).get("cards", []))
    if not all_cards:
        return []

    if chapter is not None:
        return [c for c in all_cards if int(c.get("chapter") or 0) == int(chapter)]

    if session_id is None:
        return all_cards

    # Infer chapters from captured words first, then session slug (e.g. 02-chapter-2), then currentChapter
    target_chapters = {int(c["chapter"]) for c in captures if isinstance(c.get("chapter"), int)}
    if not target_chapters:
        m = re.search(r"chapter-(\d+)", session_id, re.IGNORECASE)
        if m:
            target_chapters.add(int(m.group(1)))
        elif book and isinstance(book.get("currentChapter"), int):
            target_chapters.add(int(book["currentChapter"]))

    if not target_chapters:
        return all_cards
    return [c for c in all_cards if int(c.get("chapter") or 0) in target_chapters]


def main() -> int:
    parser = argparse.ArgumentParser(description="Export captured vocabulary words (and optional flashcards) to PDF and CSV.")
    parser.add_argument("--track", required=True, type=Path, help="Path to tracks/<book-slug>")
    parser.add_argument("--session", default=None, help="Optional session ID (omit to export all sessions in the track)")
    parser.add_argument("--include-cards", action="store_true", help="Include matching flashcards in the exported PDF")
    parser.add_argument("--chapter", type=int, default=None, help="Optional chapter number filter for flashcards")
    parser.add_argument("--out-dir", type=Path, default=None, help="Directory for exported files (default: track vocab/exports)")
    args = parser.parse_args()

    track_dir = args.track.resolve()
    book, captures, label = collect_track_captures(track_dir, session_id=args.session)
    selected_cards = (
        select_track_cards_for_export(
            track_dir,
            captures=captures,
            session_id=args.session,
            chapter=args.chapter,
            book=book,
        )
        if args.include_cards
        else []
    )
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
        cards=selected_cards,
    )

    csv_path = out_dir / f"{slug}-{suffix}-words.csv"
    pdf_name = f"{slug}-{suffix}-study-pack.pdf" if selected_cards else f"{slug}-{suffix}-words.pdf"
    pdf_path = out_dir / pdf_name
    csv_path.write_bytes(csv_bytes)
    pdf_path.write_bytes(pdf_bytes)
    print(f"Exported {len(captures)} word(s) and {len(selected_cards)} card(s) to:\n  PDF: {pdf_path}\n  CSV: {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
