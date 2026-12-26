# Reading Tech Books — Cabin OS Playbook (`AGENTS.md`)

This file is the **single source of truth** for every AI coding agent working in `Mohammed-Alama/reading-books-cabin` (GitHub Pages: `https://mohammed-alama.github.io/reading-books-cabin/`).

This repository powers the **Reading Tech Books** cabin on HiredCamp (74+ members). Every live read-aloud session serves two equal goals:

1. **Deep technical comprehension** — read together live, teach back in your own words, jump across connected chapters, and retain concepts through line-anchored 3D flashcards, Concept Maps, and Anki decks.
2. **English fluency & vocabulary growth** — coach pronunciation on the page (`A1/A2` · `B1/B2` · `C1`), capture unfamiliar words & idioms without breaking reading flow, practice aloud (`1×` & `0.75×` Slow Google Voice + Speak & Shadow drill + Cloze quiz), and export print-ready Study Packs & Word-of-the-Day PNG cards.

---

## Repository Map

- `books/` — **LOCAL ONLY (`.gitignore`d).** Raw copyrighted PDFs (`the-pragmatic-programmer.pdf`, `designing-data-intensive-applications.pdf`, etc.). Never commit.
- `cabin/` — Cabin-wide configuration (`config.yaml`), `schedule.md`, and `.gitignore`d private files (`cabin/logs/private/` for HiredCamp digests, `reader-state.json`, and local Study Pack PDF exports).
- `tracks/<book-slug>/` — Public source of truth per book track:
  - `book.yaml` — Metadata, TOC page ranges, active chapter, chapter status, and optional `lastBookmark` (public stop point; never store private member names here).
  - `reading-hints.json` — Manual facilitator reading stops/questions pinned to PDF pages.
  - `sessions/<nn>-<slug>/` — `plan.md` (pre-session), `captures.json` (captured English words with IPA, syllables, dictionary & software meanings, Arabic hints, and highlight rects), `notes.json` (live Question Parking Lot & Aha-Moments), and `recap.md` (privacy-safe public recap).
  - `vocab/` — `glossary.json` (curated English vocab entries) and `glossary.md` (readable study sheet).
  - `decks/` — `cards.json` (conceptual, scenario, and vocab flashcards with deterministic `pdfAnchor` lines & `relatedSections`) and `exports/` (`<slug>.apkg` + `<slug>.csv`).
- `reader/` — Localhost Live PDF Reading & Word-Capture web UI (`index.html`, `styles.css`, `pdf-viewer.js`, `word-hints.js`, `app.js`) for Google Meet screen sharing (not published to `docs/`).
- `templates/` — JetBrains-styled static HTML templates (`hub.html`, `flashcard-deck.html`, `vocab-sheet.html` with interactive Cloze Quiz, `concept-map.html`).
- `scripts/` — Deterministic Python utilities managed via `uv` (`Python >= 3.11`):
  - `scripts/schemas.py` — Strict schema validator for `cabin/config.yaml`, `book.yaml`, `cards.json`, `glossary.json`, `captures.json`, `notes.json`, and `reading-hints.json`.
  - `scripts/reader_store.py` & `scripts/reader_app.py` — Thread-safe localhost Live Reader server (`127.0.0.1:8765`) streaming `books/*.pdf` (HTTP Range), live word lookup + Arabic translation + Google TTS proxy, captures/notes/hints/bookmarks CRUD, PDF/CSV/PNG exports, and 1-click Wrap-Up.
  - `scripts/pronunciation.py` — Offline 4-layer mandatory IPA + syllable engine (curated software IPA → `cmudict` 134k words → morphological affixes → grapheme fallback).
  - `scripts/tech_terms.py` — 100+ `"In Software Engineering"` meanings surfaced alongside general dictionary definitions.
  - `scripts/export_words.py` — Styled A4 editorial Study Pack PDF (PyMuPDF `Story` + subsetted IPA/RTL Arabic fonts + Flashcards + Cloze Quiz worksheet + Parked Q&A + Session Readers recognition) and UTF-8 BOM CSV exports.
  - `scripts/word_card_png.py` — Renders `1080×1080` JetBrains-styled "Word of the Day" PNG social cards.
  - `scripts/session_wrapup.py` — 1-click post-session pipeline (enrich captures → merge glossary → save bookmark → write public `recap.md` → rebuild Anki & `docs/` → export local Study Pack PDF → draft bilingual Egyptian Arabic + English HiredCamp recap).
  - `scripts/link_cards_to_pdf.py` — Deterministically links `cards.json` quotes to exact PDF line rectangles and cross-chapter `relatedSections`.
  - `scripts/extract_pdf_highlights.py` — `highlights`, `toc`, and `pages` subcommands for local PDFs.
  - `scripts/export_anki.py` — Deterministic-GUID `.apkg` and UTF-8 BOM `.csv` Anki exporter.
  - `scripts/build_site.py` — Builds static GitHub Pages site into `docs/` (including `docs/.nojekyll`, `index.html`, `deck.html`, `vocab.html`, `map.html`, and downloadable Anki exports).
- `docs/` — GitHub Pages root (`docs/.nojekyll`, Study Hub, Decks, Vocab + Cloze Quiz, Concept Maps) plus engineering docs in `docs/agents/` and `docs/superpowers/`.
- `tests/` — Automated `pytest` suite (`uv run pytest -v`).
- `.agents/` — Cabin domain skills (`.agents/skills/*/SKILL.md`) and reusable subagent role prompts (`.agents/agents/*.md`).
- `assets/` — Visual assets embedded in `README.md` (`assets/cabin-os-demo.gif`).

---

## Hard Safety Rules (Non-Negotiable)

1. **Copyright protection:** Never commit PDFs, EPUBs, MOBIs, or anything inside `books/`. Never commit verbatim multi-paragraph passages from books — only original explanations, discussion prompts, and short single-sentence context quotes (or 3–8 word anchor quotes).
2. **Member privacy:** Never commit private member handles, personal contact details, raw HiredCamp chat logs, or attendee lists (`nextReader`, `readers`) to public files (`book.yaml`, `recap.md`, `docs/`). Keep private state, chat digests, and local PDF exports strictly in `.gitignore`d `cabin/logs/private/`.
3. **Read-only HiredCamp browser policy:** When inspecting the HiredCamp tab via `orca-cli`, NEVER click Send, Post, Reply, or Vote without explicit host confirmation. Always draft messages for the host to review and post.
4. **Always validate & rebuild:** After editing any YAML/JSON file in `cabin/` or `tracks/`, run:
   ```bash
   uv run python scripts/schemas.py --check-all
   uv run python scripts/build_site.py
   ```
   If `cards.json` or `glossary.json` changed, also run:
   ```bash
   uv run python scripts/export_anki.py --track tracks/<book-slug>
   ```
5. **Respect live local sessions:** Do NOT delete or alter untracked user live session folders under `tracks/*/sessions/`, and never bind port `8765` in automated tests or browser verification scripts (always use an ephemeral port like `0` or `8780+` so the host's running Live Reader is never disrupted).

---

## Engineering & Architecture Invariants

- **Strict DOM Binding Parity:** `tests/test_reader_app.py::test_reader_frontend_dom_bindings_are_complete` asserts exact 1:1 parity between `const el = { ... }` keys in `reader/app.js` and `id="..."` attributes in `reader/index.html`. Keep them synchronized on every UI change.
- **Offline Test Isolation:** `ReaderStore` defaults `arabic_fetcher` to a no-op when a mock `dictionary_fetcher` is passed so `pytest` runs 100% offline with zero live HTTP calls. Keep all tests deterministic and network-free.
- **Mandatory Pronunciation:** Every word lookup, capture, export, and PNG word card must guarantee non-empty IPA & syllables via `scripts/pronunciation.py`.
- **PopClip-Free PDF Selection:** Keep `user-select: none` on `.textLayer` and use `caretRangeFromPoint` selection so macOS PopClip never interrupts live Google Meet sessions.
- **Two Independent Zoom Levels:** Plain `-` / `+` / `0` / `Z` zoom **only** the PDF canvas (`#pdfStage`); `Cmd/Ctrl + - / + / 0` scale **only** the App UI chrome via proportional CSS zoom without distorting PDF coordinates.
- **Non-Interrupting Spotlight & Zero-Occlusion Hints:** Clicking words never pauses Spotlight auto-move and docks dialogs into the sidebar (or dimmed non-band area); word-hint chips must never overlap any PDF text span and must scale with `--pdf-scale`.
- **PyMuPDF `Story` PDF Exports:** Never use `page-break-before: always` inside a single `pymupdf.Story` loop (use separate `Story` passes per major part with a safety loop guard), and always call `doc.subset_fonts()` before saving to keep PDFs compact (~125 KB) with full IPA + RTL Arabic glyphs.
- **Git SSH Remote:** Push/pull uses personal SSH host alias `origin` (`git@alama.github.com:Mohammed-Alama/reading-books-cabin.git`).

---

## Cabin Domain Skill Routing

| Host Request / Intent | Skill to Load | Subagent Role |
| --- | --- | --- |
| Prep next session, design live reading flow, pick discussion questions, warm-up | `.agents/skills/cabin-learning-coach/SKILL.md` | `.agents/agents/learning-coach.md` |
| Extract highlighted words from PDF, curate new English words, build speaking drills | `.agents/skills/cabin-vocab-curator/SKILL.md` | `.agents/agents/vocab-curator.md` |
| Create/update conceptual/scenario/vocab flashcards, export Anki `.apkg`/`.csv`, rebuild deck | `.agents/skills/cabin-flashcard-builder/SKILL.md` | `.agents/agents/flashcard-builder.md` |
| Read HiredCamp chat, summarize what happened, draft Egyptian Arabic/English recap, announcement, or poll | `.agents/skills/cabin-ops-manager/SKILL.md` | `.agents/agents/ops-manager.md` |
| Add a new book PDF, extract TOC, plan chapter roadmap, scaffold a new reading track | `.agents/skills/cabin-book-librarian/SKILL.md` | `.agents/agents/book-librarian.md` |

---

## Standard CLI Commands

```bash
# Launch the Live PDF Reading & Word-Capture App for Google Meet screen sharing
uv run python scripts/reader_app.py --open

# Validate every YAML/JSON contract in the repo
uv run python scripts/schemas.py --check-all

# Link flashcards deterministically to exact PDF lines & cross-chapter sections
uv run python scripts/link_cards_to_pdf.py --track tracks/<book-slug>

# Extract PDF highlight/underline annotations into a session's captures.json
uv run python scripts/extract_pdf_highlights.py highlights \
  --pdf books/<book-slug>.pdf --book <book-slug> --chapter <N> \
  --session <nn-slug> --pages <START-END> \
  --out tracks/<book-slug>/sessions/<nn-slug>/captures.json

# Inspect a local PDF's Table of Contents
uv run python scripts/extract_pdf_highlights.py toc --pdf books/<book-slug>.pdf

# Print ephemeral page text for session prep (do NOT commit raw output)
uv run python scripts/extract_pdf_highlights.py pages --pdf books/<book-slug>.pdf --pages <START-END>

# Export Anki .apkg and UTF-8 BOM .csv for a track
uv run python scripts/export_anki.py --track tracks/<book-slug>

# Rebuild static GitHub Pages site in docs/
uv run python scripts/build_site.py

# Run full automated test suite
uv run pytest -v
```

---

## Agent skills

### Issue tracker

Issues and specs are tracked in GitHub (`Mohammed-Alama/reading-books-cabin`) via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role triage label vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`CONTEXT.md` and `docs/adr/` at the repo root, created lazily when needed). See `docs/agents/domain.md`.
