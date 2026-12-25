# 📚 Reading Tech Books — Cabin OS

> The open operating system, Live PDF Reading & Word-Capture app, and static Study Hub powering the **Reading Tech Books** cabin on [HiredCamp](https://hiredcamp.com/cabins/6b2c515a9d086d71ee043198?chat=general) (74+ software engineers reading live together, **Sunday–Thursday at 4:00 PM Cairo time**).

Every live read-aloud session is built around two equal goals:

1. **Deep Technical Comprehension** — read classic engineering books live together, teach back principles in your own words, jump across connected chapters, and retain concepts through Anki & 3D flashcards deterministically anchored to book lines.
2. **English Fluency & Vocabulary Growth** — coach pronunciation on the page in real time, capture unfamiliar words and tech idioms without breaking flow, practice aloud with normal (`1×`) & slow (`0.75×`) audio, and export print-ready Study Packs for every session.

---

## 🎬 Feature Walkthrough

![Reading Tech Books — Cabin OS Full Feature Demo](assets/cabin-os-demo.gif)

*Full tour: Cabin Study Hub → Continuous PDF Reader, Quick Jump (`P`), Keyboard Zoom & Themes → On-Word Pronunciation & Idiom Hints (`H`) → 7-Speed CEFR Spotlight Ruler (`L`) → PopClip-Free Word Capture + Live Arabic + `💻 In Software` Meaning → `🎙 Speak & Shadow` Drill → Styled Study Pack PDF & CSV Export → Line-Anchored Flashcards (`C`/`O`) & Cross-Chapter Jumps → 10/15/20 Min Discussion Timer (`T`) & Turn Queue (`R`) → Public Vocab Sheet (`V`) & 3D Flashcards Deck (`G`).*

---

## 🌐 Live Study Hub & Reading Tracks

Browse the published GitHub Pages site at **[mohammed-alama.github.io/reading-books-cabin](https://mohammed-alama.github.io/reading-books-cabin/)**:

| Book Track | Status | Study Resources |
| :--- | :--- | :--- |
| **The Pragmatic Programmer** *(20th Anniversary Edition)* | 🟢 Active | [3D Flashcards Deck](https://mohammed-alama.github.io/reading-books-cabin/tracks/the-pragmatic-programmer/deck.html) · [Vocab & Cloze Quiz](https://mohammed-alama.github.io/reading-books-cabin/tracks/the-pragmatic-programmer/vocab.html) · [Concept Map](https://mohammed-alama.github.io/reading-books-cabin/tracks/the-pragmatic-programmer/map.html) · Anki `.apkg` & `.csv` |
| **Designing Data-Intensive Applications** *(Martin Kleppmann)* | 🗓️ Planned | Track scaffolded in [`tracks/designing-data-intensive-applications/`](tracks/designing-data-intensive-applications/) |

---

## ✨ Key Features

### 1. Live PDF Reading & Screen-Share Workspace (`127.0.0.1:8765`)
- **Continuous Scrollable PDF Viewer** with **3 reading themes** (`Dark`, `Sepia`, `Paper`), **Zen Mode (`F`)** for full-width Google Meet screen sharing, **Quick Page Jump (`P`)**, **Keyboard-Driven Zoom (`+` / `-` / `0` / `Z`)**, and native **PDF link navigation** (clicking internal TOC / cross-reference links jumps straight to the target page without opening word capture).
- **Auto-Moving Spotlight Reading Ruler (`L`)** calibrated with **7 CEFR-friendly speeds** (`1: A1 Gentle` → `2: A2 Easy` → `3: B1 Slow` → `4: B2 Steady` → `5: C1 Smooth` → `6: Brisk` → `7: Fast`), `Space` play/pause, automatic **Auto-Skip** over empty page margins/breaks, and instant **Skip (`N`)**.
- **Discussion Timer (`T`) & Read-Aloud Turn Queue (`R`)** with `10 / 15 / 20 min` presets, chime toggle, and a private local attendee queue whose contributors are credited automatically in exported session Study Packs.
- **Exact "Where We Stopped" Bookmark & Resume Banner (`📍 Stop Here`):** Save exact page, scroll position, visible snippet, and next reader at the end of a call — next session greets you with a 1-click **Jump & Resume** banner and keeps `book.yaml` up to date.
- **Live Question Parking Lot & Aha-Moments (`?`):** Pin member questions (`❓`) or engineering insights (`💡`) to the exact PDF page while reading; jump back on click, mark resolved, and auto-include them in exported PDFs and HiredCamp recaps.

### 2. English Fluency & Word-Capture Suite (PopClip-Free)
- **Zero-Interference Word & Idiom Capture:** Click any word or drag across an idiom on the PDF without triggering macOS PopClip. Instantly fetches **IPA**, part of speech, plain-English definition, **💻 "In Software" meaning** (100+ engineering terms like *coupling*, *entropy*, *orthogonal*, *contract*, *harness*), and **live Arabic translation**, saving directly to `captures.json` with the full book sentence.
- **Google Voice Normal (`1×`) & Slow (`0.75×`) Audio:** Press **`P`** for normal pronunciation or **`S`** for pitch-preserved `0.75×` slow syllable playback in the popover, hover coach, Words tab, and speaking drill.
- **On-Word Reading Coach (`Word Hints H`) + CEFR Hint-Level Dial (`A1/A2` · `B1/B2` · `C1`):**
  - **Adaptive Density Dial:** Switch between **A1/A2 Assist** (more everyday multi-syllable guides), **B1/B2 Balanced**, and **C1 Focus** (idioms, pronunciation traps, sound-alikes & software terms only).
  - **Pronunciation Ruby Chips:** Clickable amber syllable guides above tricky words (`or-tho-go-NAL-i-ty`, `ri-ver-suh-BIL-i-tee`, `KUP-ling`) that play audio in one click.
  - **65+ Tech Idiom & Phrasal-Verb Auto-Hints:** Violet underlines with plain-English + Arabic glosses so readers never translate idioms word-for-word.
  - **40+ Sound-Alike / Confusion Warnings:** Instant hover tips for commonly confused pairs (*affect vs effect*, *principle vs principal*, *ensure vs insure*, *loose vs lose*).
  - **↻ Cross-Chapter "Seen Before" Badges:** Highlights words already captured in earlier chapters for natural spaced recall while reading.
- **1-Click `🎙 Speak & Shadow` Mini-Drill:** A 60-second wrap-up carousel right inside the **Words (`W`)** tab (`Normal 1×` → `Slow 0.75×` → `Reveal Meaning, Software Context & Book Quote` → `Speaking Prompt`) so attendees actually pronounce new words aloud before ending the call.
- **Interactive Fill-in-the-Blank (Cloze) Quiz Mode:** Automatically turns captured words and their actual book sentences into a live interactive quiz on the Study Hub (`vocab.html`) with Word Bank, score tracking, hints, and audio — plus an optional printable Cloze worksheet page inside exported Study Pack PDFs.
- **1-Click "Word of the Day" Social Card (`1080×1080` PNG):** Export any captured word (term, IPA, syllables, `💻 In Software`, Arabic anchor, and book quote) as a JetBrains-styled PNG card ready to share in HiredCamp chat.

### 3. Deterministic Flashcards, Study Packs & Anki Exports
- **Exact PDF Line Anchors (`C` / `O`):** Every flashcard links deterministically to its source PDF page and lines. Cycling cards in the sidebar auto-scrolls the book, pulses the exact passage, renders clickable **`🃏 Tip` pins**, and lists **Connected Sections** for 1-click cross-chapter jumps.
- **Interactive Book Concept Map (`map.html`):** Visualizes how `relatedSections` connect across chapters (e.g., *ETC ↔ DRY ↔ Orthogonality ↔ Reversibility ↔ Decoupling*) with chapter filters, pan/zoom, and 1-click jumps to flashcards or exact PDF lines.
- **1-Click Styled PDF Study Pack & UTF-8 BOM CSV Export:** Generates a compact, print-ready A4 editorial PDF (~125 KB with subsetted IPA + RTL Arabic fonts) combining:
  - **Session Readers & Contributors** recognition banner + **Questions & Key Insights**
  - **Part 1:** Captured Vocabulary cards (IPA, syllables, `💻 In Software`, live Arabic, book quote, notes)
  - **Part 2:** Matching Chapter Flashcards & Teach-Back Prompts
  - **Part 3:** Fill-in-the-Blank (Cloze) Practice Worksheet with Word Bank & Answer Key
- **1-Click "Wrap Up Session" Pipeline (`🚀 Wrap Up Session`):** Enriches `captures.json`, merges new terms into `glossary.json`/`glossary.md`, bookmarks where you stopped, rebuilds Anki `.apkg` + `docs/`, exports the Study Pack PDF, and generates a ready-to-paste bilingual Egyptian Arabic + English HiredCamp recap.
- **Standalone Study Hub & Anki Decks:** Rebuilds static GitHub Pages (`docs/`) with a full-screen 3D Flashcards Deck (Presenter Mode, live notes, chapter/style filters, `← Book`), English Vocabulary & Speaking Sheet, and deterministic-GUID `.apkg` / `.csv` Anki exports.

### 4. AI-Native Cabin Skills & Subagents (`.agents/`)
Auto-discovered by Antigravity, Codex, and Claude Code:

| Skill | Purpose |
| :--- | :--- |
| `cabin-learning-coach` | Design 5-step live read-aloud session plans (recall warm-up, chunks, teach-back pauses, scenarios, takeaways). |
| `cabin-vocab-curator` | Curate captured words & PDF highlights into `glossary.json` / `glossary.md` with IPA, Arabic anchors, and speaking drills. |
| `cabin-flashcard-builder` | Create conceptual, scenario, and vocab flashcards, link them to PDF lines, and export Anki `.apkg` / `.csv`. |
| `cabin-ops-manager` | Read-only HiredCamp chat digests and bilingual Egyptian Arabic + English announcements, recaps, and polls. |
| `cabin-book-librarian` | Inspect local PDF TOCs, plan chapter roadmaps, scaffold new book tracks, and rebuild the Cabin Hub. |

---

## ⌨️ Keyboard Shortcuts

Every primary control in the Live Reader is keyboard-driven with explicit keycap labels:

| Scope | Shortcut | Action |
| :--- | :--- | :--- |
| **Navigation & Zoom** | `←` / `→` or `J` / `K` | Previous / Next page · Smooth scroll |
| | `P` → `<page>` → `Enter` | Jump directly to any page number |
| | `+` / `-` / `0` / `Z` | Zoom In / Out / Fit Width / Type custom Zoom % |
| | `F` / `B` | Toggle Zen (Full-Width Screen Share) / Toggle Sidebar |
| **Reading Coaches** | `H` / `I` | Toggle On-Word Reading Hints / Drop a custom Reading Stop |
| | `L` | Toggle Auto-Moving Spotlight Ruler |
| | `Space` · `1`–`7` · `,` / `.` | Play/Pause Spotlight · Set CEFR Speed (`1` A1 → `7` Fast) · Slower/Faster |
| | `N` · `M` · `Shift+↑/↓` | Skip empty whitespace · Follow Mouse · Nudge Spotlight band |
| **Word Capture Popover** | `P` / `S` | Play Google Voice (`1×`) / Play Slow Syllable Audio (`0.75×`) |
| | `N` / `Enter` / `D` / `Esc` | Focus Quick Note / Capture or Update / Remove Word / Close |
| **Sidebar & Study Deck** | `W` / `C` / `Q` | Switch to Words / Cards / Timer & Turn Queue tab |
| | `[` / `]` / `X` / `O` | Prev Card / Next Card / Flip Card / Jump PDF to Card Passage |
| | `T` / `R` / `?` | Start or Pause Timer / Next Reader / Pin Question or Aha-Moment |
| | `G` / `V` / `A` | Open Full-Screen 3D Deck / Vocab Sheet / Manual Add Word |

---

## 🚀 Quick Start

### Prerequisites
- Python `>= 3.11` and [`uv`](https://docs.astral.sh/uv/)

### 1. Install dependencies
```bash
uv sync
```

### 2. Place your local book PDFs (never committed)
The `books/` directory is `.gitignore`d to protect publisher copyrights. Drop your legally owned local PDFs there using the track slug filename:
```text
books/
├── the-pragmatic-programmer.pdf
└── designing-data-intensive-applications.pdf
```

### 3. Launch the Live PDF Reader & Word-Capture App
```bash
uv run python scripts/reader_app.py --open
```
This starts the local server on `http://127.0.0.1:8765` and opens the Live Reader in your browser ready for Google Meet screen sharing.

---

## 🛠️ Standard CLI Workflows

```bash
# Validate every YAML/JSON contract in cabin/ and tracks/
uv run python scripts/schemas.py --check-all

# Link flashcards deterministically to exact PDF lines & connected sections
uv run python scripts/link_cards_to_pdf.py --track tracks/the-pragmatic-programmer

# Export deterministic-GUID Anki .apkg and UTF-8 BOM .csv decks
uv run python scripts/export_anki.py --track tracks/the-pragmatic-programmer

# Rebuild the static GitHub Pages Study Hub into docs/
uv run python scripts/build_site.py

# Extract PDF highlights/underlines into a session's captures.json
uv run python scripts/extract_pdf_highlights.py highlights \
  --pdf books/<book-slug>.pdf --book <book-slug> --chapter <N> \
  --session <nn-slug> --pages <START-END> \
  --out tracks/<book-slug>/sessions/<nn-slug>/captures.json

# Inspect a local PDF's Table of Contents when onboarding a new book
uv run python scripts/extract_pdf_highlights.py toc --pdf books/<book-slug>.pdf

# Run the automated test suite
uv run pytest -v
```

---

## 🗂️ Repository Structure

```text
reading-books-cabin/
├── assets/                   # README demo GIF & visual assets
├── books/                    # LOCAL ONLY (.gitignore'd) — raw PDFs
├── cabin/                    # Cabin config, schedule & local private logs (.gitignore'd)
├── tracks/<book-slug>/       # Public source of truth per reading track
│   ├── book.yaml             # Metadata, TOC page ranges & chapter status
│   ├── sessions/<nn-slug>/   # plan.md, captures.json & public recap.md
│   ├── vocab/                # glossary.json & glossary.md
│   └── decks/                # cards.json & exported Anki (.apkg / .csv)
├── reader/                   # Localhost Live PDF Reader & Word-Capture web UI
├── templates/                # JetBrains-styled HTML templates for static site
├── scripts/                  # Deterministic Python CLI & server utilities (uv)
├── docs/                     # GitHub Pages static output (Study Hub, Decks & Vocab)
├── tests/                    # Automated pytest suite
└── .agents/                  # Cross-agent skills & subagent prompts
```

---

## 🔒 Copyright & Community Privacy

- **Zero Copyrighted Book Material Committed:** `books/`, `*.pdf`, `*.epub`, and `*.mobi` are strictly `.gitignore`d. Public flashcards and glossaries contain only original explanations, teach-back prompts, and short single-sentence vocabulary context quotes.
- **Member Privacy First:** Private HiredCamp chat digests and local read-aloud attendee queues live exclusively in `.gitignore`d `cabin/logs/private/`.
- **Read-Only Community Automation:** Browser-based community checks never post, reply, or vote automatically; all announcements and recaps are drafted for host review first.
