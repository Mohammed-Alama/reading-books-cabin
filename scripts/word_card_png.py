from __future__ import annotations

import html
import re
from typing import Any

import pymupdf

from scripts.export_words import _build_font_archive


def _highlight_quote(sentence: str, term: str) -> str:
    if not sentence:
        return ""
    clean = (term or "").strip()
    if not clean:
        return html.escape(sentence)
    pattern = re.compile(re.escape(clean), re.IGNORECASE)
    parts: list[str] = []
    last = 0
    for m in pattern.finditer(sentence):
        parts.append(html.escape(sentence[last : m.start()]))
        parts.append(f'<span class="hit">{html.escape(m.group(0))}</span>')
        last = m.end()
    parts.append(html.escape(sentence[last:]))
    return "".join(parts)


def render_word_card_png(
    *,
    term: str,
    ipa: str = "",
    syllables: str = "",
    part_of_speech: str = "",
    meaning: str = "",
    tech_meaning: str = "",
    arabic_hint: str = "",
    context_sentence: str = "",
    book_title: str = "Reading Tech Books",
    chapter: int | None = None,
    page: int | None = None,
    size: int = 1080,
) -> bytes:
    """Render a crisp 1080x1080 JetBrains-styled 'Word of the Day' social card as PNG bytes."""
    clean_term = (term or "").strip()
    if not clean_term:
        raise ValueError("Term is required to render a word card")

    archive, font_css = _build_font_archive()

    pos_html = f'&nbsp;&nbsp;<span class="pos">{html.escape(part_of_speech)}</span>' if part_of_speech else ""
    pron_parts: list[str] = []
    if ipa:
        pron_parts.append(f'<span class="ipa">{html.escape(ipa)}</span>')
    if syllables:
        pron_parts.append(f'<span class="syl">{html.escape(syllables)}</span>')
    pron_html = f'<div class="pron-row">{" &nbsp;·&nbsp; ".join(pron_parts)}</div>' if pron_parts else ""

    meaning_block = ""
    if meaning or arabic_hint:
        m_text = html.escape(meaning) if meaning else "Captured live during our read-aloud session."
        ar_html = f'<div class="arabic" dir="rtl">{html.escape(arabic_hint)}</div>' if arabic_hint else ""
        meaning_block = f"""
        <div class="card-box">
          <div class="box-label">MEANING</div>
          <div class="meaning-text">{m_text}</div>
          {ar_html}
        </div>
        """

    tech_block = (
        f"""
        <div class="tech-box">
          <div class="tech-label">IN SOFTWARE ENGINEERING</div>
          <div class="tech-text">{html.escape(tech_meaning)}</div>
        </div>
        """
        if tech_meaning
        else ""
    )

    quote_trimmed = (context_sentence or "").strip()
    if len(quote_trimmed) > 220:
        quote_trimmed = quote_trimmed[:217].rstrip() + "..."
    quote_block = (
        f'<div class="quote-box">“{_highlight_quote(quote_trimmed, clean_term)}”</div>'
        if quote_trimmed
        else ""
    )

    loc_bits = [book_title]
    if chapter:
        loc_bits.append(f"Ch {chapter}")
    if page:
        loc_bits.append(f"p.{page}")
    loc_label = " · ".join(b for b in loc_bits if b)

    term_size = "68px" if len(clean_term) <= 14 else ("56px" if len(clean_term) <= 20 else "46px")

    css = f"""
    {font_css}
    body {{
      font-family: "CabinSans", "CabinIPA", sans-serif;
      color: #f0f1f4;
      margin: 0;
      padding: 0;
    }}
    .eyebrow {{
      font-size: 16px;
      font-weight: 700;
      letter-spacing: 2.2px;
      color: #e5a93c;
      text-transform: uppercase;
      margin-bottom: 18px;
    }}
    .term-row {{
      margin-bottom: 10px;
    }}
    .term {{
      font-size: {term_size};
      font-weight: 700;
      color: #f0f1f4;
      line-height: 1.08;
    }}
    .pos {{
      display: inline;
      font-size: 18px;
      font-weight: 700;
      color: #38b2ac;
      background-color: #1c3133;
      border: 1px solid #2b5d60;
      padding: 3px 12px;
      vertical-align: middle;
    }}
    .pron-row {{
      font-size: 23px;
      margin-top: 10px;
      margin-bottom: 26px;
      color: #868a91;
    }}
    .ipa {{
      font-family: "CabinIPA", "CabinSans", sans-serif;
      color: #38b2ac;
    }}
    .syl {{
      color: #e5a93c;
      font-weight: 700;
    }}
    .card-box {{
      background-color: #232528;
      border: 1.5px solid #3d4047;
      border-radius: 18px;
      padding: 24px 28px;
      margin-bottom: 18px;
    }}
    .box-label {{
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 1.6px;
      color: #868a91;
      margin-bottom: 10px;
    }}
    .meaning-text {{
      font-size: 26px;
      line-height: 1.42;
      color: #f0f1f4;
    }}
    .arabic {{
      font-family: "CabinArabic", "CabinIPA", sans-serif;
      font-size: 28px;
      color: #e5a93c;
      margin-top: 14px;
      text-align: right;
      direction: rtl;
    }}
    .tech-box {{
      background-color: #212438;
      border: 1.5px solid #4c5799;
      border-left: 6px solid #818cf8;
      border-radius: 16px;
      padding: 20px 26px;
      margin-bottom: 18px;
    }}
    .tech-label {{
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 1.4px;
      color: #a5b4fc;
      margin-bottom: 8px;
    }}
    .tech-text {{
      font-size: 22px;
      line-height: 1.4;
      color: #e0e7ff;
    }}
    .quote-box {{
      background-color: #1c1e22;
      border-left: 5px solid #e5a93c;
      border-radius: 10px;
      padding: 18px 24px;
      font-size: 21px;
      line-height: 1.48;
      color: #bcbec4;
      font-style: italic;
      margin-bottom: 10px;
    }}
    .hit {{
      color: #e5a93c;
      font-weight: 700;
      font-style: normal;
    }}
    """

    body_html = f"""
    <html>
      <body>
        <div class="eyebrow">READING TECH BOOKS · WORD OF THE DAY</div>
        <div class="term-row">
          <span class="term">{html.escape(clean_term)}</span>{pos_html}
        </div>
        {pron_html}
        {meaning_block}
        {tech_block}
        {quote_block}
      </body>
    </html>
    """

    # Compose onto a single square vector PDF page and rasterize to 1080x1080 PNG
    mediabox = pymupdf.Rect(0, 0, float(size), float(size))
    content_rect = pymupdf.Rect(72, 78, size - 72, size - 118)

    story = pymupdf.Story(html=body_html, user_css=css, archive=archive)
    buf = pymupdf.MemoryFile() if hasattr(pymupdf, "MemoryFile") else None
    del buf  # Use BytesIO with DocumentWriter

    import io

    out_buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(out_buf)
    device = writer.begin_page(mediabox)
    story.place(content_rect)
    story.draw(device)
    writer.end_page()
    writer.close()

    doc = pymupdf.open(stream=out_buf.getvalue(), filetype="pdf")
    try:
        page_obj = doc[0]
        # Draw JetBrains dark canvas behind the Story content
        bg = page_obj.new_shape()
        bg.draw_rect(mediabox)
        bg.finish(fill=(0.086, 0.090, 0.102), color=None)
        # Top dual-tone amber -> teal accent bar
        bg.draw_rect(pymupdf.Rect(0, 0, size * 0.62, 12))
        bg.finish(fill=(0.898, 0.663, 0.235), color=None)
        bg.draw_rect(pymupdf.Rect(size * 0.62, 0, size, 12))
        bg.finish(fill=(0.220, 0.698, 0.675), color=None)
        # Subtle inner border frame
        bg.draw_rect(pymupdf.Rect(34, 38, size - 34, size - 34))
        bg.finish(fill=None, color=(0.239, 0.251, 0.278), width=1.5)
        # Footer divider bar
        bg.draw_line(pymupdf.Point(72, size - 96), pymupdf.Point(size - 72, size - 96))
        bg.finish(color=(0.239, 0.251, 0.278), width=1.2)
        bg.commit(overlay=False)

        # Draw crisp footer branding overlay
        page_obj.insert_text(
            pymupdf.Point(72, size - 60),
            loc_label[:72],
            fontsize=17,
            fontname="helv",
            color=(0.525, 0.541, 0.569),
        )
        badge_txt = "READING TECH CABIN"
        tw = pymupdf.get_text_length(badge_txt, fontname="hebo", fontsize=15)
        page_obj.insert_text(
            pymupdf.Point(size - 72 - tw, size - 60),
            badge_txt,
            fontsize=15,
            fontname="hebo",
            color=(0.898, 0.663, 0.235),
        )

        pix = page_obj.get_pixmap(dpi=72, alpha=False)
        return pix.tobytes("png")
    finally:
        doc.close()
