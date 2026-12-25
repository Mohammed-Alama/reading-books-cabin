# Live PDF Reading & Word-Capture App — Design Spec

**Date:** 2026-12-25
**Sub-project:** 2 of 3 (Live Reading & Word-Capture App)
**Status:** Draft for Review
**Scope:** Localhost Cabin Reader server (`scripts/reader_store.py`, `scripts/reader_app.py`), PDF.js live screen-share frontend (`reader/`), backwards-compatible highlight `rects` extension in `captures.json`, instant dictionary/pronunciation lookup, collapsible live session sidebar (Words Today, Chapter Flashcards, Timer & Reader Turn Queue), automated tests, and Cabin OS docs integration.

---

## 1. Problem & Goal

During live **Reading Tech Books** sessions on Google Meet, the host shares a local book PDF from `books/` while members take turns reading aloud in English. Today:
- Marking unfamiliar English words in an external PDF viewer breaks reading flow and requires manual post-session extraction.
- Looking up pronunciation or a quick meaning forces switching windows while screen-sharing.
- Running the discussion timer, checking chapter flashcards, and tracking whose turn it is to read requires juggling multiple browser tabs.

**Goal:** Provide a single-command localhost app (`uv run python scripts/reader_app.py --open`) in the same JetBrains dark/light design system as Cabin OS that renders any registered book PDF cleanly for Google Meet screen-sharing, captures highlighted words/idioms directly into `tracks/<slug>/sessions/<session>/captures.json` on disk, offers instant on-click pronunciation & meaning preview, and puts captured words, chapter flashcards, timer, and read-aloud turn tracking into a collapsible side panel.

---

## 2. Architecture & File Map

Zero new Python dependencies and zero Node/Vite build pipeline — powered by Python's stdlib `ThreadingHTTPServer`, existing `pymupdf` + `pyyaml` + `scripts/schemas.py`, and a modular PDF.js frontend in `reader/`.

```text
reading-tech-cabin/
├── scripts/
│   ├── schemas.py                # Extended with optional normalized `rects` validation on captures.json
│   ├── reader_store.py           # Pure domain, PDF sentence lookup, captures CRUD, dictionary cache, host state
│   └── reader_app.py             # Localhost ThreadingHTTPServer (127.0.0.1:8765) + REST API + static server
├── reader/                       # Local host UI (NOT published to docs/)
│   ├── index.html                # App shell (top bar, PDF stage, floating popover, collapsible sidebar)
│   ├── styles.css                # JetBrains tokens, Paper/Sepia/Dark PDF themes, text layer, highlights, spotlight
│   ├── pdf-viewer.js             # PDF.js canvas + text layer, zoom, selection -> normalized rects, highlight overlays
│   └── app.js                    # API client, popover lookup/capture, Words/Cards/Session sidebar tabs, shortcuts
├── cabin/logs/private/
│   └── reader-state.json         # .gitignored host resume state (book, session, page, zoom, theme, readers)
└── tests/
    ├── test_reader_store.py      # Unit tests for store, sentence extraction, lookup fallback, path safety
    └── test_reader_app.py        # Live HTTP server integration tests (Range PDF streaming, capture CRUD)
```

---

## 3. Screen-Share UX & Live Interactions

### 3.1 Top Control Bar
- **Book Selector:** Lists all tracks registered in `cabin/config.yaml` (showing local PDF availability).
- **Session Selector / Input:** Choose an existing session folder (e.g., `01-chapter-1`) or enter a new session slug (e.g., `02-chapter-2`); created on disk upon first capture.
- **Chapter Jump Dropdown:** Populated from `tracks/<slug>/book.yaml` (`startPage`), jumping straight to any chapter.
- **Page & Zoom Controls:** Previous/Next page (`←`/`→`), direct page input (`73 / 490`), Zoom (`-` / `%` / `+`, `75%`–`225%`, Fit Width).
- **Reading Theme Switcher:** `Paper` (raw PDF), `Sepia` (warm reduced-glare filter), `Dark` (smart `invert(0.88) hue-rotate(180deg)` filter for comfortable evening Google Meet screen sharing).
- **Live Toggles:** Spotlight Reading Ruler (`L`), Discussion Timer pill (`T`), Active Reader badge, Zen/Presenter Mode (`F` hides sidebar for maximum book width), Sidebar toggle (`B`).

### 3.2 PDF Reading Canvas & Persistent Highlights
- Uses **PDF.js 4.x** ES module (`canvas` + aligned selectable `textLayer`) so both single-word double-clicks and multi-word idiom selections (e.g., `"boiled frog"`, `"stone soup"`) work natively at any zoom level.
- Capturing a selection computes normalized `0.0–1.0` bounding boxes (`rects: [{x, y, w, h}]`) relative to the PDF page viewport and renders translucent amber highlight overlays over the page.
- Highlights persist in `captures.json` and re-render automatically whenever returning to that page or reopening the app at any zoom level. Clicking an existing highlight opens its quick preview, note editor, and delete option.
- **Spotlight Reading Ruler (`L`):** Optional translucent horizontal reading band that softly dims above and below the active line and follows pointer movement or `Shift+↑`/`Shift+↓` so Google Meet viewers never lose their place.

### 3.3 Floating Word-Capture & Instant Lookup Popover
Triggered automatically when selecting 1–60 characters of text on the PDF page:
- Shows the selected term + **🔊 Listen** button (plays Dictionary API MP3 audio if available, otherwise falls back to browser `window.speechSynthesis` at `en-US`, rate `0.92`).
- Queries `GET /api/lookup?book=<slug>&word=<term>`:
  1. Checks `tracks/<slug>/vocab/glossary.json` first (instant match with IPA, plain meaning, and Arabic hint).
  2. Otherwise queries `https://api.dictionaryapi.dev/api/v2/entries/en/<word>` via the local backend (2-second timeout, in-memory cache).
  3. On timeout, offline, or multi-word idiom miss, degrades cleanly (`"Quick lookup unavailable — use Listen or add a note"`) without blocking capture.
- Includes an optional single-line note input and a primary **Capture Word (`Enter`)** button that POSTs to disk immediately and shows a confirmation toast.

### 3.4 Collapsible Right Sidebar (3 Tabs)
1. **Words Today:** Live list of all captured terms for the active session (`captures.json`), showing term, page badge, quick Listen button, inline editable note, Jump-to-page click, and delete button.
2. **Flashcards:** Loads the active track's `decks/cards.json`, auto-filtered to the current chapter (with an "All Chapters" toggle), letting the host flip a Teach-Back or Discussion Prompt card right beside the PDF during a reading pause.
3. **Session & Turn Queue:**
   - Built-in **Discussion Timer** (2 / 5 / 10 min presets, start/pause/reset, soft Web Audio chime, synced with top-bar timer pill).
   - **Read-Aloud Turn Queue:** Host types attendee names (one per line or comma-separated, saved locally in `reader-state.json` — never committed to git!), clicks **Next Reader** to cycle turns, and shows an optional subtle `"Reading: <name>"` pill in the top bar.

---

## 4. Data Contracts & REST API

### 4.1 Backwards-Compatible `captures.json` Extension

Preserves all required fields from Sub-project 1 and adds optional `rects`:

```json
{
  "id": "the-pragmatic-programmer:p92:orthogonality",
  "term": "orthogonality",
  "chapter": 2,
  "page": 92,
  "contextSentence": "In computing, the term has come to signify a kind of independence or decoupling.",
  "note": "key architecture term",
  "capturedAt": "2026-12-25T16:35:00+02:00",
  "source": "live-app",
  "status": "new",
  "rects": [
    {"x": 0.241, "y": 0.412, "w": 0.118, "h": 0.019}
  ]
}
```

- `scripts/schemas.py` validates `rects` when present (list of dicts with numeric `x`, `y`, `w`, `h` in `[0.0, 1.0]`) while accepting captures without `rects` from `pdf-highlight` or `manual` sources.

### 4.2 Localhost REST API (`scripts/reader_app.py`)

Bound strictly to `127.0.0.1` (default port `8765`, configurable via `--port`, with `--open` flag to launch the default browser):

| Method & Route | Purpose |
| --- | --- |
| `GET /` & `GET /assets/<file>` | Serves `reader/index.html`, `styles.css`, `pdf-viewer.js`, `app.js` |
| `GET /api/tracks` | Returns cabin metadata, registered tracks with `book.yaml` chapters, `pdfAvailable` boolean, existing session IDs, and saved `reader-state.json` |
| `GET /api/tracks/<slug>/pdf` | Streams `books/<slug>.pdf` (from `book.yaml`'s `localPdf`) with `Accept-Ranges: bytes` and HTTP `206 Partial Content` support |
| `GET /api/tracks/<slug>/cards` | Returns `tracks/<slug>/decks/cards.json` |
| `GET /api/tracks/<slug>/sessions/<session>/captures` | Returns `captures.json` for the session (returns empty `captures: []` if session doesn't exist yet) |
| `POST /api/tracks/<slug>/sessions/<session>/captures` | Body: `{term, page, contextSentence?, note?, rects?}`. Infers `chapter` from `book.yaml`, extracts clean surrounding sentence via `pymupdf` (fallback to client text), upserts by deterministic `id`, validates via `schemas.py`, writes `captures.json`, returns created/updated capture |
| `PATCH /api/tracks/<slug>/sessions/<session>/captures/<id>` | Updates `note` (and optionally `status`) for an existing capture and writes validated `captures.json` |
| `DELETE /api/tracks/<slug>/sessions/<session>/captures/<id>` | Removes capture by `id` from `captures.json` |
| `POST /api/state` | Saves host reading state (`book`, `session`, `page`, `zoom`, `pdfTheme`, `readers`, `activeReaderIdx`) to `.gitignore`d `cabin/logs/private/reader-state.json` |
| `GET /api/lookup?book=<slug>&word=<term>` | Local `glossary.json` lookup first → cached `dictionaryapi.dev` (2s timeout) → graceful offline response |

---

## 5. Security, Error Handling & Edge Cases

1. **Localhost-only binding:** Hard-coded default host `127.0.0.1` so local PDFs and write APIs are never exposed on external networks.
2. **Strict path validation:** Track slugs and session IDs must match `^[a-z0-9][a-z0-9-]*$`. Resolved paths for PDFs, `captures.json`, and `reader/` assets are verified with `Path.resolve().is_relative_to(...)`; invalid paths return `400` or `404`.
3. **Missing local PDF:** `GET /api/tracks/<slug>/pdf` returns `404` JSON; UI displays a clear banner showing the expected `books/<slug>.pdf` path while keeping the sidebar (Flashcards, Words, Timer) functional.
4. **Offline / Dictionary API failure:** `lookup_word` catches `URLError`, `TimeoutError`, and `JSONDecodeError`, returning `{source: "offline", term, meaning: "", ipa: "", audioUrl: ""}` cleanly within 2 seconds.
5. **Duplicate word on same page:** Upserting an existing deterministic `id` updates `note` and `rects` without duplicating the entry or resetting `"curated"` status.
6. **Privacy:** Reader turn queue names and last-read state live exclusively in `.gitignore`d `cabin/logs/private/reader-state.json`, never in public `tracks/` files.

---

## 6. Verification & Cabin OS Integration

1. **Automated Unit Tests (`tests/test_reader_store.py`):**
   - Schema validation accepts valid normalized `rects` and rejects out-of-range coordinates.
   - Chapter resolution from `book.yaml` page ranges, `pymupdf` sentence extraction on synthetic PDF, upsert dedupe (preserving `"curated"`), note patch, and delete.
   - Local-glossary-first lookup and mocked offline/online `dictionaryapi.dev` fallback.
   - Path-traversal rejection (`../secret`, invalid session IDs).
2. **Automated HTTP Server Tests (`tests/test_reader_app.py`):**
   - Ephemeral-port `ThreadingHTTPServer` integration test covering `GET /`, `/api/tracks`, `/api/tracks/<slug>/pdf` (full + `Range: bytes=0-99`), `POST`/`PATCH`/`DELETE` capture persistence to disk, and `400`/`404` responses.
3. **Live Browser End-to-End Check (Orca):**
   - Launch `uv run python scripts/reader_app.py --port 8765`, inspect in Orca's embedded browser against `books/the-pragmatic-programmer.pdf`, confirm Chapter 2 (`p.73`) renders cleanly, verify Paper/Sepia/Dark themes, Spotlight toggle, sidebar tabs (Words, Flashcards, Timer & Reader Queue), zero console errors, and clean up temporary test artifacts.
4. **Docs Update:**
   - Document `uv run python scripts/reader_app.py --open` in `AGENTS.md` and `.agents/skills/cabin-vocab-curator/SKILL.md`.
