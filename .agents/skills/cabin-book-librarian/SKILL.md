---
name: cabin-book-librarian
description: >-
  Onboard new technical books or parallel reading tracks into Cabin OS: inspect local PDF
  tables of contents, estimate a realistic chapter-by-chapter reading roadmap, scaffold
  tracks/<book-slug>/ with valid book.yaml/vocab/decks files, register the track in
  cabin/config.yaml, and rebuild the Cabin Hub.
---

# Cabin Book & Chapter Librarian

Turn any new technical book into a clean, multi-session Cabin OS track ready for live read-aloud sessions.

## Step-by-Step Procedure

1. **Identify the book slug & source:**
   - Choose a clean lowercase kebab-case slug (e.g., `fundamentals-of-data-engineering`).
   - Check if a local PDF exists in `books/<slug>.pdf` (remind the host that `books/` is `.gitignore`d and never committed).
2. **Extract Table of Contents (if PDF is available):**
   ```bash
   uv run python scripts/extract_pdf_highlights.py toc --pdf books/<slug>.pdf
   ```
   Derive clean chapter numbers, titles, and 1-based `startPage`/`endPage` ranges. If no local PDF exists yet, ask the host for the chapter list or build `book.yaml` with `localPdf: ""` and `startPage: null`.
3. **Scaffold `tracks/<slug>/`:**
   - `tracks/<slug>/book.yaml` (`status: "planned"` or `"active"`, `currentChapter: 1`, all chapters listed with `status: "upcoming"`)
   - `tracks/<slug>/sessions/` (create directory; optionally add `roadmap.md` estimating realistic 15–25 page read-aloud sessions)
   - `tracks/<slug>/vocab/glossary.json` (`{"book": "<slug>", "entries": []}`) and `glossary.md`
   - `tracks/<slug>/decks/cards.json` (`chapters` map populated from `book.yaml`, `"cards": []`)
4. **Register the track:**
   - Add `{slug: "<slug>", status: "<status>"}` to `cabin/config.yaml` and update `cabin/schedule.md`.
5. **Validate & Rebuild Hub:**
   ```bash
   uv run python scripts/schemas.py --check-all
   uv run python scripts/build_site.py
   ```
6. Report the scaffolded track path, chapter count, estimated session count, and confirm the track now appears on `docs/index.html`.

## Guardrails

- Never commit PDFs or extract full chapter text into tracked files.
- Never modify other existing tracks when onboarding a new book.
