# Cabin OS — Repo Structure, Skills, Agents & Study Pipeline Design

**Date:** 2026-12-25
**Sub-project:** 1 of 3 (Cabin OS Foundation)
**Status:** Draft for Review
**Scope:** Repository architecture, cross-agent skills & role prompts, deterministic Python study/export utilities, static GitHub Pages output, and migration of existing cabin assets.

---

## 1. Context & Problem Statement

The **Reading Tech Books** cabin on HiredCamp (74+ members) runs live group read-aloud sessions over Google Meet (currently reading *The Pragmatic Programmer*, with *Designing Data-Intensive Applications* planned and additional tracks like Data Engineering possible). Sessions serve two equal goals:

1. **Deep technical comprehension** through live read-aloud, teach-back explanations, and real-world engineering discussion (avoiding passive lectures and rote memorization).
2. **English fluency and vocabulary growth** by capturing unfamiliar English words encountered during live reading and turning them into pronunciation, usage, and speaking-practice material.

Currently, assets live loose in the repo root (two local book PDFs and a monolithic 1,692-line standalone HTML flashcard file), there is no structured way to export marked words from PDFs into English study materials, and preparing sessions, Anki decks, and HiredCamp recaps is manual.

### Decomposition Across Sub-projects

This repo will be built in three cleanly bounded sub-projects sharing the same JSON/YAML data contracts:

- **Sub-project 1 (This Spec — Cabin OS):** Repo structure, public-repo copyright guardrails, 5 cross-agent domain skills + role prompts, 3 thin Python utilities (PDF highlight extractor, Anki exporter, GitHub Pages builder), and migration of existing assets.
- **Sub-project 2 (Next):** Live Reading & Word-Capture Web App for Google Meet screen-sharing (integrated PDF reader + one-click word capture directly into `captures.json` + timer/notes/flashcards).
- **Sub-project 3 (Optional Future Enhancement):** Expanded community study portals or automated publishing workflows if needed beyond GitHub Pages + HiredCamp drafts.

---

## 2. Architecture Overview

Cabin OS follows a **Track-Centric Static Hub** architecture:

- **LLMs handle pedagogy, curation, and community writing** via 5 focused skills in `.agents/skills/` and role prompts in `.agents/agents/`, routed by root `AGENTS.md` (with `CLAUDE.md` pointing to it for cross-agent compatibility across Antigravity, Claude Code, and Codex).
- **Deterministic Python scripts handle exact file parsing and packaging** (`pymupdf` for PDF annotations/TOC/page text, `genanki` for `.apkg`/`.csv` generation, Python stdlib for static HTML/GitHub Pages assembly).
- **Structured JSON/YAML files in `tracks/<book-slug>/` are the single source of truth**, consumed by both the Python exporters today and the Sub-project 2 Live Reader App later.
- **Public GitHub Pages (`docs/`) requires zero JS build tooling**, serving the Cabin Hub, data-driven JetBrains-style Live Read-Aloud Flashcard decks, and searchable English Vocab sheets with browser audio pronunciation.

---

## 3. Repository Layout & Git Hygiene

```text
reading-tech-cabin/
├── AGENTS.md                        # Cross-agent playbook, repo map, skill routing, hard rules
├── CLAUDE.md                        # Concise pointer to AGENTS.md for Claude Code
├── .gitignore                       # Permanently blocks books/, *.pdf, *.epub, cabin/logs/private/, .venv/
├── pyproject.toml                   # Python project config (pymupdf, genanki, pyyaml, pytest)
├── .agents/
│   ├── skills/
│   │   ├── cabin-learning-coach/SKILL.md
│   │   ├── cabin-vocab-curator/SKILL.md
│   │   ├── cabin-flashcard-builder/SKILL.md
│   │   ├── cabin-ops-manager/SKILL.md
│   │   └── cabin-book-librarian/SKILL.md
│   └── agents/                      # Thin subagent role prompts for parallel post-session runs
│       ├── learning-coach.md
│       ├── vocab-curator.md
│       ├── flashcard-builder.md
│       ├── ops-manager.md
│       └── book-librarian.md
├── books/                           # LOCAL ONLY (.gitignored) — raw book PDFs
│   ├── the-pragmatic-programmer.pdf
│   └── designing-data-intensive-applications.pdf
├── cabin/                           # Cross-track cabin operations
│   ├── config.yaml                  # Cabin metadata, HiredCamp URL, default schedule, track registry
│   ├── schedule.md                  # Current schedule and upcoming sessions
│   └── logs/
│       └── private/                 # .gitignored raw HiredCamp digests and drafts
├── tracks/                          # Public source of truth per book
│   ├── the-pragmatic-programmer/
│   │   ├── book.yaml                # Book metadata, chapters, progress status
│   │   ├── sessions/
│   │   │   └── 01-chapter-1/
│   │   │       ├── plan.md          # Pre-session 5-step read-aloud plan
│   │   │       ├── captures.json    # Raw captured English words + page + sentence context
│   │   │       └── recap.md         # Public session summary & takeaways
│   │   ├── vocab/
│   │   │   ├── glossary.json        # Enriched English vocabulary entries
│   │   │   └── glossary.md          # Rendered readable Markdown vocab sheet
│   │   └── decks/
│   │       ├── cards.json           # Understanding-first flashcards (65 existing cards migrated here)
│   │       └── exports/             # Generated Anki .apkg and .csv files
│   └── designing-data-intensive-applications/
│       ├── book.yaml
│       ├── sessions/
│       ├── vocab/
│       └── decks/
├── templates/                       # Reusable HTML templates (JetBrains dark/light design system)
│   ├── hub.html
│   ├── flashcard-deck.html
│   └── vocab-sheet.html
├── scripts/
│   ├── schemas.py                   # Validation helpers for YAML/JSON contracts
│   ├── extract_pdf_highlights.py    # PDF annotation extractor (highlights, toc, pages)
│   ├── export_anki.py               # Deterministic .apkg + .csv generator
│   └── build_site.py                # Static GitHub Pages generator for docs/
├── tests/                           # Pytest suite (synthetic PDF fixtures, schema, Anki, site tests)
└── docs/                            # GitHub Pages publishing root
    ├── index.html                   # Cabin Hub
    ├── tracks/<slug>/deck.html      # Live Read-Aloud Flashcard Deck per book
    ├── tracks/<slug>/vocab.html     # Searchable English Vocab & Pronunciation Sheet per book
    └── superpowers/specs/           # Design documents
```

### Public-Repo Copyright & Privacy Guardrails

1. **Zero copyrighted files in git:** `books/`, `*.pdf`, `*.epub`, and `*.mobi` are blocked in `.gitignore`.
2. **No verbatim book dumps:** Skills prohibit copying multi-paragraph book passages into committed files. Only original summaries, discussion scenarios, and short single-sentence context quotes (for vocabulary entries) may be committed.
3. **Member privacy:** Raw HiredCamp chat digests that include member names/messages are stored under `cabin/logs/private/` (`.gitignore`d). Public `recap.md` files record only technical topics, takeaways, and study links.

---

## 4. Data Contracts (Schemas)

All schemas are validated by `scripts/schemas.py` before export or site generation.

### 4.1 `cabin/config.yaml`

```yaml
cabin:
  name: "Reading Tech Books"
  platform: "HiredCamp"
  chatUrl: "https://hiredcamp.com/cabins/6b2c515a9d086d71ee043198?chat=general"
  defaultSchedule: "Sunday–Thursday at 4:00 PM Cairo time"
  siteBaseUrl: "" # Set once GitHub Pages URL is enabled
tracks:
  - slug: "the-pragmatic-programmer"
    status: "active"
  - slug: "designing-data-intensive-applications"
    status: "planned"
```

### 4.2 `tracks/<slug>/book.yaml`

```yaml
slug: "the-pragmatic-programmer"
title: "The Pragmatic Programmer"
subtitle: "Your Journey to Mastery, 20th Anniversary Edition"
authors:
  - "David Thomas"
  - "Andrew Hunt"
localPdf: "books/the-pragmatic-programmer.pdf"
status: "active" # active | planned | completed
currentChapter: 2
chapters:
  - number: 1
    title: "A Pragmatic Philosophy"
    startPage: 1
    endPage: 34
    status: "completed" # completed | in_progress | upcoming
```

### 4.3 `tracks/<slug>/sessions/<session>/captures.json`

Shared inbox contract written by `extract_pdf_highlights.py` today and by Sub-project 2's Live Reader App later:

```json
{
  "book": "the-pragmatic-programmer",
  "sessionId": "02-chapter-2",
  "captures": [
    {
      "id": "the-pragmatic-programmer:p39:orthogonality",
      "term": "orthogonality",
      "chapter": 2,
      "page": 39,
      "contextSentence": "In computing, the term has come to signify a kind of independence or decoupling.",
      "note": "",
      "capturedAt": "2026-12-26T16:35:00+02:00",
      "source": "pdf-highlight",
      "status": "new"
    }
  ]
}
```

- `source`: `"pdf-highlight"` | `"live-app"` | `"manual"`
- `status`: `"new"` | `"curated"` | `"skipped"`
- `id`: deterministic key `<book>:p<page>:<normalized-term>` to guarantee idempotent merges across repeated extractions.

### 4.4 `tracks/<slug>/vocab/glossary.json`

```json
{
  "book": "the-pragmatic-programmer",
  "entries": [
    {
      "id": "the-pragmatic-programmer:vocab:orthogonality",
      "term": "orthogonality",
      "ipa": "/ɔːrˌθɒɡ.əˈnæl.ə.ti/",
      "syllables": "or-thog-o-NAL-i-ty",
      "partOfSpeech": "noun",
      "simpleMeaning": "Independence between components so changing one does not break another.",
      "arabicHint": "استقلالية المكونات عن بعضها",
      "bookContext": "In computing, the term has come to signify a kind of independence or decoupling.",
      "workplaceExample": "Keeping billing and notifications orthogonal let us swap email providers without touching checkout code.",
      "speakingPrompt": "Describe one part of your current project that is NOT orthogonal and how it slows you down.",
      "chapter": 2,
      "page": 39,
      "sessionId": "02-chapter-2",
      "tags": ["architecture", "design"]
    }
  ]
}
```

### 4.5 `tracks/<slug>/decks/cards.json`

Preserves all fields from the existing 65-card HTML deck while adding `cardStyle`, `sourceRef`, and `tags` for multi-style study and Anki export:

```json
{
  "book": "the-pragmatic-programmer",
  "title": "The Pragmatic Programmer",
  "subtitle": "Live Read-Aloud Study Deck · 20th Anniversary Edition",
  "chapters": {
    "1": "Ch 1: A Pragmatic Philosophy",
    "2": "Ch 2: A Pragmatic Approach"
  },
  "cards": [
    {
      "id": "ch1-t1",
      "chapter": 1,
      "cardStyle": "concept",
      "type": "Tip",
      "tipNumber": 1,
      "tipName": "Care About Your Craft",
      "question": "Why spend your life developing software unless you care about doing it well?",
      "answer": "Software craftsmanship matters...",
      "discussion": "What does 'caring about your craft' look like on a tight deadline?",
      "speakerNote": "Sets the tone for the entire book: mastery begins with attitude, not tools.",
      "sourceRef": "Ch 1, Tip 1",
      "tags": ["craftsmanship", "mindset"]
    }
  ]
}
```

- `cardStyle`: `"concept"` | `"scenario"` | `"vocab"` (defaults to `"concept"` for migrated cards).

---

## 5. Skills, Agent Roles & Learning Workflow

### 5.1 Root Routing (`AGENTS.md` and `CLAUDE.md`)

- `AGENTS.md` defines the cabin's mission, folder map, hard safety rules (copyright, privacy, read-only HiredCamp), Python CLI invocation conventions, and a clear routing table mapping natural-language requests to the 5 skills.
- `CLAUDE.md` points directly to `AGENTS.md` so Claude Code, Codex, and Antigravity share a single source of truth without drift.

### 5.2 The 5 Skills (`.agents/skills/<name>/SKILL.md`)

| Skill | Responsibility | Primary Inputs | Primary Outputs |
| --- | --- | --- | --- |
| `cabin-learning-coach` | Designs live read-aloud session plans using the 5-step learning loop (Recall Warm-up → Read-Aloud Chunks → Teach-Back Pause → Real-World Scenario → Micro-Takeaway) | `book.yaml`, previous `recap.md`, `extract_pdf_highlights.py pages` stdout from local PDF | `sessions/<nn>-<slug>/plan.md` |
| `cabin-vocab-curator` | Captures and enriches unfamiliar English words into pronunciation, tech-context usage, Arabic anchors, and speaking drills | `extract_pdf_highlights.py` output, `captures.json`, or raw pasted words | Updated `vocab/glossary.json`, `vocab/glossary.md`, and `"curated"` status in `captures.json` |
| `cabin-flashcard-builder` | Creates understanding-first `concept`, `scenario`, and `vocab` cards (never rote memorization), exports Anki decks, and rebuilds GitHub Pages | `plan.md`, `recap.md`, `glossary.json`, existing `cards.json` | Updated `decks/cards.json`, `decks/exports/<slug>.apkg` + `.csv`, rebuilt `docs/` |
| `cabin-ops-manager` | Reads HiredCamp chat (strictly read-only via `orca-cli`), summarizes activity, and drafts Egyptian Arabic + English recaps, reminders, and polls | HiredCamp browser tab, `cabin/config.yaml`, `schedule.md`, `recap.md` | Private digests in `cabin/logs/private/`, public `recap.md`, ready-to-paste HiredCamp message drafts |
| `cabin-book-librarian` | Onboards new books or parallel reading tracks, extracts PDF TOCs, proposes realistic pacing plans, and scaffolds track folders | Local PDF in `books/` (via `extract_pdf_highlights.py toc`) or book metadata | New `tracks/<slug>/` scaffold, `book.yaml`, updated `cabin/config.yaml`, rebuilt `docs/index.html` |

### 5.3 Subagent Role Prompts (`.agents/agents/`)

Five thin role definitions (`learning-coach.md`, `vocab-curator.md`, `flashcard-builder.md`, `ops-manager.md`, `book-librarian.md`) each reference their matching `SKILL.md` and specify output handoff contracts. This enables parallel post-session execution: after a call, the host can extract PDF highlights once, then run **Vocab Curator**, **Flashcard Builder**, and **Ops Manager** concurrently.

### 5.4 Live Read-Aloud Session Blueprint (Encoded in `cabin-learning-coach`)

Every 60–90 minute session follows five repeatable phases designed to train both engineering reasoning and spoken English:

1. **Recall Warm-up (5 min):** 2 concept/scenario cards from last session + 3 previous English words spoken in sentences.
2. **Read-Aloud Chunks (25–35 min):** 1–2 page reading turns; members read aloud in English while the host marks unfamiliar words in the PDF (or Live Reader App in Sub-project 2).
3. **Teach-Back Pause (10–15 min):** The reader summarizes the section in their own words (English first, Arabic fallback allowed to keep psychological safety high).
4. **Scenario Discussion (15 min):** 1–2 discussion/scenario cards applying the chapter's ideas to real codebases.
5. **Micro-Takeaway (5 min):** Each participant names 1 engineering takeaway and 1 new English phrase they will reuse this week.

---

## 6. Deterministic Python Utilities (`scripts/`)

Managed with `pyproject.toml` (Python 3.11+, dependencies: `pymupdf`, `genanki`, `pyyaml`; dev: `pytest`).

### 6.1 `scripts/schemas.py`
- Validates `cabin/config.yaml`, `book.yaml`, `captures.json`, `glossary.json`, and `cards.json`.
- Raises descriptive errors containing file path, item ID/index, and missing/invalid field names.
- Runnable standalone (`python scripts/schemas.py --check-all`) for CI or pre-commit sanity checks.

### 6.2 `scripts/extract_pdf_highlights.py`
Three explicit subcommands/modes:
1. **`highlights`** (`--pdf`, `--book`, `--chapter`, `--session`, optional `--pages START-END`, `--out`):
   - Iterates PDF annotations (`Highlight`, `Underline`, `Squiggly`, `StrikeOut`, `Text`, `FreeText`).
   - Reconstructs highlighted text from quad points/rectangles on the page and extracts the enclosing full sentence from the page text layer.
   - Merges idempotently into `captures.json` by deterministic `id` (never overwriting `"curated"` items).
   - Emits clear warning/exit messaging if PDF is missing, has no text layer, or contains 0 matching annotations.
2. **`toc`** (`--pdf`):
   - Outputs PDF bookmarks/outline with chapter titles and 1-based page numbers as JSON to stdout.
3. **`pages`** (`--pdf`, `--pages START-END`):
   - Prints clean extracted text for the given 1-based inclusive page range to stdout for ephemeral LLM prep (never auto-written to tracked files).

### 6.3 `scripts/export_anki.py`
- CLI: `python scripts/export_anki.py --track tracks/<slug>`
- Validates `cards.json` (and `glossary.json` if present) via `schemas.py`.
- Builds `decks/exports/<slug>.apkg` using `genanki` with two clean, dark-friendly styled Note Models:
  - **Cabin Concept/Scenario Model:** Front = Book/Chapter badge + Style badge + Tip/Topic + Question/Scenario; Back = Answer + Group Discussion Prompt + Speaker Note.
  - **Cabin English Vocab Model:** Front = Term + Book Context Sentence + Speaking Challenge; Back = IPA + Syllables + Plain Meaning + Arabic Anchor + Workplace Example.
- Derives stable deterministic Anki `guid` values from `sha256(card.id)` / `sha256(entry.id)` so re-importing updated `.apkg` files preserves members' spaced-repetition schedules.
- Also writes `decks/exports/<slug>.csv` with UTF-8 BOM (`utf-8-sig`) so Excel, Notion, and Anki CSV import display Arabic hints without garbled characters.

### 6.4 `scripts/build_site.py`
- CLI: `python scripts/build_site.py [--root .]`
- Validates cabin config and every track before building `docs/`.
- Renders three static outputs using lightweight placeholder substitution + JSON data injection (zero JS build pipeline):
  1. **`docs/index.html`** (from `templates/hub.html`): Cabin Hub listing active & planned tracks, current chapter progress, schedule, and direct links to each track's Live Deck, Vocab Sheet, Session Recaps, and Anki `.apkg`/`.csv` download.
  2. **`docs/tracks/<slug>/deck.html`** (from `templates/flashcard-deck.html`): Refactored directly from the existing JetBrains-themed `the_pragmatic_programmer_live_read_aloud_flashcards.html`, preserving Presenter Mode, Discussion Timer, Live Group Notes, keyboard shortcuts (`Space`, arrows, `F`, `T`), dark/light toggle, Add Custom Card modal, and chapter filtering — upgraded to load track metadata & cards dynamically from injected `cards.json` and support filtering by `cardStyle` (`All`, `Concept`, `Scenario`, `Vocab`).
  3. **`docs/tracks/<slug>/vocab.html`** (from `templates/vocab-sheet.html`): Matching JetBrains dark/light design, searchable by term/meaning, filterable by chapter/session, showing IPA, syllable breakdown, plain meaning, Arabic hint, book sentence, workplace example, speaking prompt, and a **Listen** button powered by the browser's Web Speech API (`window.speechSynthesis`, graceful fallback if unavailable).
- Copies each track's generated `.apkg` and `.csv` into `docs/tracks/<slug>/downloads/` (when present) so members can download them straight from GitHub Pages.

---

## 7. Error Handling & Edge Cases

| Failure Scenario | Handling |
| --- | --- |
| Local PDF not found in `books/` | `extract_pdf_highlights.py` exits non-zero with exact expected path; skills fall back cleanly to manual word list or user-supplied chapter notes. |
| PDF has 0 saved annotations or scanned image pages without text | Script prints explicit diagnostic (`0 annotations found` or `no text layer on pages X-Y`) instead of silently writing an empty success message. |
| Malformed JSON/YAML in `tracks/` or `cabin/` | `schemas.py` fails fast before modifying `docs/` or `decks/exports/`, reporting exact file path and invalid field. |
| Track has no vocab entries yet (e.g., planned DDIA track) | `build_site.py` renders a clean empty-state Vocab Sheet and skips vocab Anki sub-cards without erroring. |
| Browser without `speechSynthesis` support | Vocab Sheet hides or disables the Listen button cleanly while keeping IPA and syllable breakdown visible. |
| HiredCamp browser tab unavailable or closed | `cabin-ops-manager` reports the missing tab clearly and proceeds using local `sessions/` files if drafting recaps. |

---

## 8. Migration of Existing Assets & Verification Plan

### 8.1 Initial Migration
1. Commit `.gitignore` first on a fresh git repository before moving or adding any files.
2. Move the two existing PDFs into `books/` (`books/the-pragmatic-programmer.pdf` and `books/designing-data-intensive-applications.pdf`) and confirm `git status` does not show them.
3. Extract all **65 existing cards** and chapter names from `the_pragmatic_programmer_live_read_aloud_flashcards.html` into `tracks/the-pragmatic-programmer/decks/cards.json`.
4. Convert the HTML/CSS/JS shell of `the_pragmatic_programmer_live_read_aloud_flashcards.html` into `templates/flashcard-deck.html`, rebuild `docs/tracks/the-pragmatic-programmer/deck.html`, verify feature parity, and remove the old root HTML file.
5. Scaffold both initial tracks:
   - `tracks/the-pragmatic-programmer/` (`status: active`, Ch 1 completed, Ch 2 next, with an initial `sessions/01-chapter-1/recap.md` based on Session 1).
   - `tracks/designing-data-intensive-applications/` (`status: planned`, TOC extracted from the local PDF into `book.yaml`).

### 8.2 Verification & Automated Tests (`tests/`)
- **`tests/test_schemas.py`:** Valid and invalid payloads for `book.yaml`, `captures.json`, `glossary.json`, and `cards.json`.
- **`tests/test_pdf_highlights.py`:** Creates a temporary synthetic 2-page PDF via `pymupdf` with bookmarks and Highlight/Underline annotations; tests `highlights` extraction, surrounding-sentence capture, idempotent deduplication (preserving `"curated"` status), `toc`, `pages`, and missing-file / zero-annotation handling.
- **`tests/test_export_anki.py`:** Verifies `.apkg` is a valid zip containing `collection.anki2`/`collection.anki21`, verifies deterministic GUID stability across repeated runs, and verifies UTF-8 BOM `.csv` output with Arabic hints.
- **`tests/test_build_site.py`:** Builds into a temp output directory and checks `index.html`, `deck.html`, and `vocab.html` exist, contain zero unreplaced template placeholders, embed all 65 migrated cards intact, and have valid relative links.
- **Git & Browser Smoke Check:** Verify `git status --ignored` ignores `books/*.pdf` and `cabin/logs/private/`, and inspect generated `docs/index.html`, `deck.html`, and `vocab.html` in Orca's browser to confirm zero console errors and visual parity.
