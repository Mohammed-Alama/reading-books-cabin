# Reading Tech Books — Cabin OS Playbook (`AGENTS.md`)

This repository is the operating hub for the **Reading Tech Books** cabin on HiredCamp (74+ members). Every live read-aloud session serves two equal goals:

1. **Deep technical comprehension** — read together live, teach back in your own words, and connect book principles to real software engineering scenarios.
2. **English fluency & vocabulary growth** — capture unfamiliar English words during live reading and turn them into pronunciation, workplace usage, speaking prompts, and spaced-repetition practice.

---

## Repository Map

- `books/` — **LOCAL ONLY (`.gitignore`d).** Raw book PDFs live here (`the-pragmatic-programmer.pdf`, `designing-data-intensive-applications.pdf`, etc.).
- `cabin/` — Cabin-wide configuration (`config.yaml`), `schedule.md`, and `.gitignore`d private HiredCamp chat digests (`cabin/logs/private/`).
- `tracks/<book-slug>/` — Public source of truth per book track:
  - `book.yaml` — Book metadata, TOC page ranges, active chapter, and chapter completion status.
  - `sessions/<nn>-<slug>/` — `plan.md` (pre-session), `captures.json` (raw marked English words), `recap.md` (public session summary).
  - `vocab/` — `glossary.json` (structured English vocab entries) and `glossary.md` (readable study sheet).
  - `decks/` — `cards.json` (conceptual, scenario, and vocab flashcards) and `exports/` (`<slug>.apkg` + `<slug>.csv`).
- `templates/` — Reusable JetBrains-styled HTML templates (`hub.html`, `flashcard-deck.html`, `vocab-sheet.html`).
- `reader/` — Localhost Live PDF Reading & Word-Capture web UI (`index.html`, `styles.css`, `pdf-viewer.js`, `app.js`) for Google Meet screen sharing (not published to `docs/`).
- `scripts/` — Deterministic Python utilities managed via `uv`:
  - `scripts/schemas.py` — Validates `cabin/config.yaml` and all track YAML/JSON files.
  - `scripts/reader_store.py` & `scripts/reader_app.py` — Localhost Live Reader server (`127.0.0.1:8765`) streaming `books/*.pdf`, looking up words, and saving captures directly to `captures.json`.
  - `scripts/extract_pdf_highlights.py` — `highlights`, `toc`, and `pages` subcommands.
  - `scripts/export_anki.py` — Generates deterministic-GUID `.apkg` and UTF-8 BOM `.csv` decks.
  - `scripts/build_site.py` — Builds static GitHub Pages output into `docs/`.
- `docs/` — GitHub Pages root (`index.html`, `tracks/<slug>/deck.html`, `tracks/<slug>/vocab.html`, and downloadable Anki exports).
- `.agents/skills/` — 5 domain-specific skills (auto-discovered by Antigravity, Codex, and Claude Code).
- `.agents/agents/` — 5 subagent role prompts for parallel post-session execution.

---

## Hard Safety Rules (Non-Negotiable)

1. **Copyright protection:** Never commit PDFs, EPUBs, or anything inside `books/`. Never commit verbatim multi-paragraph passages from books — only original explanations, discussion prompts, and short single-sentence context quotes for vocabulary entries.
2. **Member privacy:** Never commit private member handles, personal contact details, or raw HiredCamp chat logs to public files. Save raw HiredCamp digests strictly in `.gitignore`d `cabin/logs/private/`.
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

---

## Skill Routing Table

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

# Run automated test suite
uv run pytest -v
```
