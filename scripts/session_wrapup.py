from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

from scripts.build_site import build_site
from scripts.export_anki import export_track_anki
from scripts.export_words import (
    export_captures_pdf,
    select_track_cards_for_export,
)
from scripts.extract_pdf_highlights import _normalize_slug
from scripts.schemas import (
    load_json,
    load_yaml,
    validate_captures_json,
    validate_glossary_json,
)
from scripts.tech_terms import lookup_tech_meaning


def render_glossary_markdown(book_title: str, entries: list[dict[str, Any]]) -> str:
    """Render a clean, human-readable Markdown vocabulary study sheet from glossary entries."""
    lines = [
        f"# {book_title} — English Vocabulary & Speaking Sheet",
        "",
        f"Curated English terms captured during live read-aloud sessions ({len(entries)} total).",
        "",
    ]
    if not entries:
        lines.append("_No curated vocabulary entries yet._")
        return "\n".join(lines) + "\n"

    for entry in entries:
        term = entry.get("term", "")
        pos = entry.get("partOfSpeech", "")
        ipa = entry.get("ipa", "")
        syl = entry.get("syllables", "")
        ch = entry.get("chapter", "")
        pg = entry.get("page", "")
        lines.append(f"## {term} (`{pos}`) — Ch {ch}, p.{pg}")
        lines.append(f"- **Pronunciation:** `{ipa}` · `{syl}`")
        lines.append(f"- **Meaning:** {entry.get('simpleMeaning', '')}")
        lines.append(f"- **Arabic Anchor:** {entry.get('arabicHint', '')}")
        lines.append(f"- **In the Book:** \"{entry.get('bookContext', '')}\"")
        lines.append(f"- **At Work:** {entry.get('workplaceExample', '')}")
        lines.append(f"- **Speak Aloud:** {entry.get('speakingPrompt', '')}")
        lines.append("")
    return "\n".join(lines)


def _auto_workplace_example(term: str, tech_meaning: str) -> str:
    if tech_meaning:
        return f"In engineering reviews, '{term}' refers to: {tech_meaning}"
    return f"Try using '{term}' naturally in your next PR description or daily standup update."


def _auto_speaking_prompt(term: str) -> str:
    return f"Explain '{term}' in your own words and share one example from a project you worked on."


def build_hiredcamp_recap(
    *,
    book_title: str,
    book_slug: str,
    session_id: str,
    chapter: int | None,
    pages_covered: str,
    captures: list[dict[str, Any]],
    notes: list[dict[str, Any]],
    readers: list[str],
    site_base_url: str,
    next_stop_page: int | None = None,
) -> str:
    """Generate a ready-to-paste bilingual Egyptian Arabic + English HiredCamp recap draft."""
    base = (site_base_url or "").rstrip("/")
    deck_url = f"{base}/tracks/{book_slug}/deck.html" if base else ""
    vocab_url = f"{base}/tracks/{book_slug}/vocab.html" if base else ""
    map_url = f"{base}/tracks/{book_slug}/map.html" if base else ""

    ch_txt = f"Chapter {chapter}" if chapter else session_id
    pages_txt = pages_covered or (f"up to p.{next_stop_page}" if next_stop_page else "live reading")

    lines = [
        f"📚 Recap — {book_title} ({ch_txt} · {pages_txt})",
        "",
        "يعطيكم العافية جميعاً على سيشن النهاردة! 🙌🔥",
        f"النهاردة قرأنا سوا في **{book_title}** ({ch_txt} — {pages_txt}) وناقشنا أهم الأفكار التطبيقية في الشغل.",
        "",
    ]

    if readers:
        lines.append("🎙️ **شكر خاص لكل اللي قرأوا وشاركوا النهاردة:**")
        lines.append(" · ".join(readers))
        lines.append("")

    if captures:
        lines.append(f"🗣️ **أهم الكلمات الإنجليزية اللي وقفنا عندها ({len(captures)} words):**")
        for cap in captures[:12]:
            term = str(cap.get("term") or "").strip()
            ipa = str(cap.get("ipa") or "").strip()
            ar = str(cap.get("arabicHint") or "").strip()
            tm = str(cap.get("techMeaning") or "").strip()
            bits = [f"• **{term}**"]
            if ipa:
                bits.append(f"`{ipa}`")
            if ar:
                bits.append(f"— {ar}")
            if tm:
                bits.append(f"(💻 {tm})")
            lines.append(" ".join(bits))
        if len(captures) > 12:
            lines.append(f"• ... +{len(captures) - 12} more words in the Study Pack PDF!")
        lines.append("")

    if notes:
        lines.append("💡 **أسئلة ونقاط مهمة من نقاش السيشن:**")
        for n in notes[:8]:
            icon = "❓" if n.get("kind") == "question" else "💡"
            pg = f" (p.{n['page']})" if n.get("page") else ""
            lines.append(f"{icon} {n.get('text', '')}{pg}")
        lines.append("")

    if next_stop_page:
        lines.append(f"📍 **السيشن الجاية هنكمّل من:** p.{next_stop_page}")
        lines.append("")

    if base:
        lines.append("🔗 **Study Materials (Flashcards, Cloze Quiz, Concept Map & Anki):**")
        lines.append(f"• 3D Flashcards: {deck_url}")
        lines.append(f"• English Vocab & Cloze Quiz: {vocab_url}")
        lines.append(f"• Book Concept Map: {map_url}")
        lines.append("")

    lines.append("📎 المرفق: Study Pack PDF (الكلمات + الفلاش كاردز + كويز Fill-in-the-Blank) — قولولي أكتر كلمة أو فكرة عجبتكم النهاردة 👇")
    return "\n".join(lines).strip()


def run_session_wrapup(
    store: Any,
    *,
    slug: str,
    session_id: str,
    chapter: int | None = None,
    stop_page: int | None = None,
    scroll_ratio: float | None = None,
    stop_snippet: str = "",
    next_reader: str = "",
    readers: list[str] | None = None,
    pages_covered: str = "",
    include_cards: bool = True,
    include_cloze: bool = True,
    rebuild_site: bool = True,
) -> dict[str, Any]:
    """Execute the complete 1-click post-session wrap-up pipeline deterministically."""
    track_dir = store._track_dir(slug)
    cap_path = store._captures_path(slug, session_id)
    book = load_yaml(track_dir / "book.yaml")
    config = load_yaml(store.repo_root / "cabin" / "config.yaml")
    site_base_url = str((config.get("cabin") or {}).get("siteBaseUrl") or "")

    # 1. Load & enrich captures.json
    cap_payload = store.get_captures(slug, session_id)
    captures: list[dict[str, Any]] = [dict(c) for c in cap_payload.get("captures", [])]
    enriched_count = 0
    for entry in captures:
        term = str(entry.get("term") or "").strip()
        if not term:
            continue
        changed = False
        if not entry.get("techMeaning"):
            tm = lookup_tech_meaning(term)
            if tm:
                entry["techMeaning"] = tm
                changed = True
        if not entry.get("meaning") or not entry.get("arabicHint"):
            info = store.lookup_word(slug, term)
            for k in ("ipa", "partOfSpeech", "meaning", "techMeaning", "arabicHint", "syllables"):
                if info.get(k) and not entry.get(k):
                    entry[k] = info[k]
                    changed = True
        if changed:
            enriched_count += 1

    # 2. Merge new captures into tracks/<slug>/vocab/glossary.json (preserving curated entries)
    glossary_path = track_dir / "vocab" / "glossary.json"
    glossary_md_path = track_dir / "vocab" / "glossary.md"
    glossary_data = load_json(glossary_path) if glossary_path.exists() else {"book": slug, "entries": []}
    existing_entries: list[dict[str, Any]] = list(glossary_data.get("entries", []))
    existing_terms = {str(e.get("term") or "").strip().lower() for e in existing_entries}
    existing_ids = {str(e.get("id") or "") for e in existing_entries}

    added_to_glossary = 0
    for cap in captures:
        term = str(cap.get("term") or "").strip()
        if not term or term.lower() in existing_terms:
            cap["status"] = "curated"
            continue
        gid = f"{slug}:vocab:{_normalize_slug(term)}"
        if gid in existing_ids:
            cap["status"] = "curated"
            continue
        meaning = str(cap.get("meaning") or cap.get("techMeaning") or f"Key term from {book['title']}.").strip()
        arabic = str(cap.get("arabicHint") or "مصطلح تقني من الكتاب").strip()
        ipa = str(cap.get("ipa") or f"/{term.lower()}/").strip()
        syllables = str(cap.get("syllables") or term).strip()
        pos = str(cap.get("partOfSpeech") or "term").strip()
        ctx = str(cap.get("contextSentence") or f"Encountered on page {cap.get('page', 1)}.").strip()
        tm = str(cap.get("techMeaning") or "").strip()
        new_entry = {
            "id": gid,
            "term": term,
            "ipa": ipa,
            "syllables": syllables,
            "partOfSpeech": pos,
            "simpleMeaning": meaning,
            "arabicHint": arabic,
            "bookContext": ctx,
            "workplaceExample": _auto_workplace_example(term, tm),
            "speakingPrompt": _auto_speaking_prompt(term),
            "chapter": int(cap.get("chapter") or chapter or book.get("currentChapter") or 1),
            "page": int(cap.get("page") or 1),
            "sessionId": session_id,
            "tags": ["session-capture"] + (["software"] if tm else []),
        }
        existing_entries.append(new_entry)
        existing_terms.add(term.lower())
        existing_ids.add(gid)
        cap["status"] = "curated"
        added_to_glossary += 1

    if captures or cap_path.exists():
        new_cap_payload = {"book": slug, "sessionId": session_id, "captures": captures}
        validate_captures_json(new_cap_payload, str(cap_path))
        cap_path.parent.mkdir(parents=True, exist_ok=True)
        cap_path.write_text(json.dumps(new_cap_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    new_glossary = {"book": slug, "entries": existing_entries}
    validate_glossary_json(new_glossary, str(glossary_path))
    glossary_path.parent.mkdir(parents=True, exist_ok=True)
    glossary_path.write_text(json.dumps(new_glossary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    glossary_md_path.write_text(render_glossary_markdown(book["title"], existing_entries), encoding="utf-8")

    # 3. Save optional "Where We Stopped" bookmark
    bookmark = None
    if stop_page and int(stop_page) >= 1:
        bookmark = store.save_bookmark(
            slug=slug,
            page=int(stop_page),
            chapter=chapter,
            scroll_ratio=scroll_ratio,
            snippet=stop_snippet,
            session_id=session_id,
            next_reader=next_reader,
        )
        book = load_yaml(track_dir / "book.yaml")

    # 4. Load parked session questions & insights
    notes_payload = store.get_notes(slug, session_id)
    notes_items: list[dict[str, Any]] = list(notes_payload.get("items", []))

    # 5. Write privacy-safe public sessions/<sid>/recap.md (no private member handles)
    resolved_chapter = chapter or (bookmark["chapter"] if bookmark else None) or book.get("currentChapter")
    pages_list = sorted({int(c["page"]) for c in captures if isinstance(c.get("page"), int)})
    if not pages_covered and pages_list:
        pages_covered = f"p.{pages_list[0]}–{pages_list[-1]}" if len(pages_list) > 1 else f"p.{pages_list[0]}"
    elif not pages_covered and stop_page:
        pages_covered = f"through p.{stop_page}"

    today_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    recap_lines = [
        f"# Session {session_id} — {book['title']} (Chapter {resolved_chapter})",
        "",
        f"- **Date:** {today_str}",
        f"- **Coverage:** {pages_covered or 'Live read-aloud session'}",
        f"- **English Vocabulary Captured:** {len(captures)}",
        f"- **Discussion Questions & Insights:** {len(notes_items)}",
        "",
    ]
    if captures:
        recap_lines.append("## Key English Vocabulary")
        for cap in captures:
            ar = f" — {cap['arabicHint']}" if cap.get("arabicHint") else ""
            recap_lines.append(f"- **{cap['term']}** (`p.{cap.get('page', '?')}`){ar}: {cap.get('meaning') or cap.get('techMeaning') or ''}")
        recap_lines.append("")
    if notes_items:
        recap_lines.append("## Session Questions & Key Insights")
        for n in notes_items:
            tag = "Question" if n.get("kind") == "question" else "Aha-Moment"
            recap_lines.append(f"- **[{tag} · p.{n.get('page', '?')}]** {n.get('text', '')}")
        recap_lines.append("")

    recap_path = track_dir / "sessions" / session_id / "recap.md"
    recap_path.parent.mkdir(parents=True, exist_ok=True)
    recap_path.write_text("\n".join(recap_lines), encoding="utf-8")

    # 6. Export Study Pack PDF locally to .gitignore'd cabin/logs/private/exports/
    raw_readers = readers if readers is not None else store.load_state().get("readers") or []
    clean_readers: list[str] = []
    seen_r: set[str] = set()
    for r in raw_readers:
        nm = re.sub(r"\s+", " ", str(r or "")).strip()
        if nm and nm.lower() not in seen_r:
            seen_r.add(nm.lower())
            clean_readers.append(nm)

    selected_cards = (
        select_track_cards_for_export(
            track_dir,
            captures=captures,
            session_id=session_id,
            chapter=resolved_chapter,
            book=book,
        )
        if include_cards
        else []
    )
    pdf_bytes = export_captures_pdf(
        captures,
        book_title=book["title"],
        book_subtitle=book.get("subtitle", ""),
        session_label=session_id,
        authors=book.get("authors", []),
        cards=selected_cards,
        readers=clean_readers,
        notes=notes_items,
        include_cloze=include_cloze,
    )
    private_exports_dir = store.repo_root / "cabin" / "logs" / "private" / "exports"
    private_exports_dir.mkdir(parents=True, exist_ok=True)
    pdf_out_path = private_exports_dir / f"{slug}-{session_id}-study-pack.pdf"
    pdf_out_path.write_bytes(pdf_bytes)

    # 7. Rebuild Anki (.apkg + .csv) and Static GitHub Pages Site (docs/)
    anki_exported = False
    site_rebuilt = False
    if rebuild_site:
        export_track_anki(track_dir)
        anki_exported = True
        build_site(store.repo_root)
        site_rebuilt = True

    # 8. Draft ready-to-paste bilingual HiredCamp recap
    hiredcamp_draft = build_hiredcamp_recap(
        book_title=book["title"],
        book_slug=slug,
        session_id=session_id,
        chapter=resolved_chapter,
        pages_covered=pages_covered,
        captures=captures,
        notes=notes_items,
        readers=clean_readers,
        site_base_url=site_base_url,
        next_stop_page=int(stop_page) if stop_page else None,
    )

    return {
        "ok": True,
        "book": slug,
        "sessionId": session_id,
        "chapter": resolved_chapter,
        "capturesCount": len(captures),
        "enrichedCount": enriched_count,
        "addedToGlossary": added_to_glossary,
        "totalGlossary": len(existing_entries),
        "notesCount": len(notes_items),
        "cardsIncluded": len(selected_cards),
        "ankiExported": anki_exported,
        "siteRebuilt": site_rebuilt,
        "bookmark": bookmark,
        "recapPath": str(recap_path.relative_to(store.repo_root)),
        "pdfPath": str(pdf_out_path.relative_to(store.repo_root)),
        "hiredcampRecap": hiredcamp_draft,
    }
