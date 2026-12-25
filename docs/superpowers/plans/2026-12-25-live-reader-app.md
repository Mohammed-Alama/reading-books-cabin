# Live PDF Reading & Word-Capture App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the single-command localhost Live PDF Reading & Word-Capture App (`uv run python scripts/reader_app.py --open`) so the host can screen-share any local book PDF on Google Meet, double-click or drag-select unfamiliar English words/idioms for instant lookup + pronunciation + direct capture to `captures.json`, and run chapter flashcards, a discussion timer, spotlight reading ruler, and read-aloud turn rotation from one clean interface.

**Architecture:** Pure-Python stdlib `ThreadingHTTPServer` bound strictly to `127.0.0.1` (`scripts/reader_app.py`) delegating domain logic, `pymupdf` sentence extraction, schema-validated `captures.json` CRUD, and cached `dictionaryapi.dev` lookup to `scripts/reader_store.py`, paired with a zero-build JetBrains-styled PDF.js 4.x frontend in `reader/` (`index.html`, `styles.css`, `pdf-viewer.js`, `app.js`).

**Tech Stack:** Python 3.11+ (`uv`, stdlib `http.server` / `urllib.request`, `pymupdf`, `pyyaml`, `pytest`), PDF.js 4.x ES module, Tailwind CDN (JetBrains dark/light design tokens), Web Speech API, Web Audio API.

---

## File Map

| Path | Responsibility |
| --- | --- |
| `scripts/schemas.py` | Add optional normalized `rects` validation on `captures.json` entries |
| `tests/test_schemas.py` | Test valid & invalid `rects` coordinates on `captures.json` |
| `scripts/reader_store.py` | Track listing, chapter lookup, `pymupdf` sentence extraction, capture upsert/patch/delete, local-glossary + cached Dictionary API lookup, private `reader-state.json` persistence, path-traversal guard |
| `tests/test_reader_store.py` | Unit tests for all `reader_store.py` behaviors and edge cases |
| `scripts/reader_app.py` | Localhost `ThreadingHTTPServer` (`127.0.0.1:8765`), static asset serving, HTTP `Range` PDF streaming, REST API, CLI (`--port`, `--open`) |
| `tests/test_reader_app.py` | Live ephemeral-port HTTP integration tests for every endpoint |
| `reader/index.html` | App shell: top bar, PDF stage, floating lookup/capture popover, collapsible right sidebar (Words / Flashcards / Timer & Readers) |
| `reader/styles.css` | JetBrains dark/light tokens, Paper/Sepia/Dark PDF filters, aligned textLayer, amber highlight boxes, Spotlight reading band |
| `reader/pdf-viewer.js` | PDF.js rendering, zoom/fit-width, selection → normalized `rects`, highlight overlay rendering & click inspection |
| `reader/app.js` | API client, popover lookup & pronunciation, `Enter` instant capture, Words/Flashcards/Timer/Reader-queue UI, keyboard shortcuts |
| `AGENTS.md`, `.agents/skills/cabin-vocab-curator/SKILL.md` | Document `uv run python scripts/reader_app.py --open` live session workflow |

---

### Task 1: Backwards-Compatible `rects` Support in `scripts/schemas.py`

**Files:**
- Modify: `scripts/schemas.py`
- Modify: `tests/test_schemas.py`

- [ ] **Step 1: Add failing tests for `rects` validation in `tests/test_schemas.py`**

Append to `tests/test_schemas.py`:

```python
def test_validate_captures_json_accepts_valid_rects_and_rejects_out_of_bounds():
    valid = {
        "book": "the-pragmatic-programmer",
        "sessionId": "02-chapter-2",
        "captures": [
            {
                "id": "the-pragmatic-programmer:p92:orthogonality",
                "term": "orthogonality",
                "chapter": 2,
                "page": 92,
                "contextSentence": "Orthogonality means decoupling.",
                "note": "",
                "capturedAt": "2026-12-25T16:35:00+02:00",
                "source": "live-app",
                "status": "new",
                "rects": [{"x": 0.2, "y": 0.4, "w": 0.15, "h": 0.02}],
            }
        ],
    }
    validate_captures_json(valid, "captures.json")

    bad = json.loads(json.dumps(valid))
    bad["captures"][0]["rects"] = [{"x": 1.2, "y": 0.4, "w": 0.1, "h": 0.02}]
    with pytest.raises(SchemaError, match="rects"):
        validate_captures_json(bad, "captures.json")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_schemas.py::test_validate_captures_json_accepts_valid_rects_and_rejects_out_of_bounds -v`
Expected: FAIL (currently does not raise `SchemaError` on out-of-bounds `rects`).

- [ ] **Step 3: Add `rects` validation in `scripts/schemas.py`**

Inside `validate_captures_json` (after `_require_enum(c, "status", ...)`):

```python
        if "rects" in c and c["rects"] is not None:
            rects = c["rects"]
            if not isinstance(rects, list):
                raise SchemaError(f"{path}: captures[{idx}].rects must be a list")
            for r_idx, rect in enumerate(rects):
                r = _require_dict(rect, path, f"captures[{idx}].rects[{r_idx}]")
                for coord in ("x", "y", "w", "h"):
                    val = r.get(coord)
                    if isinstance(val, bool) or not isinstance(val, (int, float)):
                        raise SchemaError(f"{path}: captures[{idx}].rects[{r_idx}].{coord} must be a number")
                    if not (0.0 <= float(val) <= 1.0):
                        raise SchemaError(
                            f"{path}: captures[{idx}].rects[{r_idx}].{coord} must be in [0.0, 1.0], got {val!r}"
                        )
```

- [ ] **Step 4: Run tests to verify pass and commit**

Run:
```bash
uv run pytest tests/test_schemas.py -v
git add scripts/schemas.py tests/test_schemas.py
git commit -m "feat: validate optional normalized highlight rects in captures.json"
```
Expected: PASS (7 passed).

---

### Task 2: Domain & Persistence Store (`scripts/reader_store.py`)

**Files:**
- Create: `scripts/reader_store.py`
- Create: `tests/test_reader_store.py`

- [ ] **Step 1: Write failing unit tests in `tests/test_reader_store.py`**

```python
import json
from pathlib import Path
import pymupdf
import pytest
import yaml

from scripts.reader_store import ReaderStore, InvalidIdentifierError


def _seed_reader_repo(tmp_path: Path) -> Path:
    (tmp_path / "cabin" / "logs" / "private").mkdir(parents=True)
    (tmp_path / "books").mkdir()
    (tmp_path / "cabin" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "cabin": {
                    "name": "Reading Tech Books",
                    "platform": "HiredCamp",
                    "chatUrl": "https://hiredcamp.com/cabins/demo",
                    "defaultSchedule": "Sun-Thu 4:00 PM",
                    "siteBaseUrl": "",
                },
                "tracks": [{"slug": "demo-book", "status": "active"}],
            }
        ),
        encoding="utf-8",
    )

    doc = pymupdf.open()
    p1 = doc.new_page()
    p1.insert_text((72, 100), "Chapter One starts cleanly. Great teams value agency and craftsmanship.", fontsize=12)
    p2 = doc.new_page()
    p2.insert_text((72, 100), "Chapter Two covers design. Good systems embrace orthogonality for safer change.", fontsize=12)
    doc.save(tmp_path / "books" / "demo-book.pdf")
    doc.close()

    track = tmp_path / "tracks" / "demo-book"
    (track / "vocab").mkdir(parents=True)
    (track / "decks").mkdir(parents=True)
    (track / "sessions" / "01-chapter-1").mkdir(parents=True)
    (track / "book.yaml").write_text(
        yaml.safe_dump(
            {
                "slug": "demo-book",
                "title": "Demo Book",
                "subtitle": "Sub",
                "authors": ["Ada"],
                "localPdf": "books/demo-book.pdf",
                "status": "active",
                "currentChapter": 2,
                "chapters": [
                    {"number": 1, "title": "Philosophy", "startPage": 1, "endPage": 1, "status": "completed"},
                    {"number": 2, "title": "Approach", "startPage": 2, "endPage": 2, "status": "in_progress"},
                ],
            }
        ),
        encoding="utf-8",
    )
    (track / "vocab" / "glossary.json").write_text(
        json.dumps(
            {
                "book": "demo-book",
                "entries": [
                    {
                        "id": "demo-book:vocab:agency",
                        "term": "agency",
                        "ipa": "/ˈeɪ.dʒən.si/",
                        "syllables": "A-gen-cy",
                        "partOfSpeech": "noun",
                        "simpleMeaning": "Ability to act and make independent choices.",
                        "arabicHint": "القدرة على أخذ زمام المبادرة",
                        "bookContext": "Great teams value agency.",
                        "workplaceExample": "Engineers with agency propose fixes instead of waiting.",
                        "speakingPrompt": "When did you show agency this month?",
                        "chapter": 1,
                        "page": 1,
                        "sessionId": "01-chapter-1",
                        "tags": ["mindset"],
                    }
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (track / "decks" / "cards.json").write_text(
        json.dumps({"book": "demo-book", "title": "Demo Book", "subtitle": "Sub", "chapters": {"1": "Ch 1"}, "cards": []}),
        encoding="utf-8",
    )
    return tmp_path


def test_list_tracks_and_pdf_path_resolution(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    payload = store.list_tracks()
    assert len(payload["tracks"]) == 1
    track = payload["tracks"][0]
    assert track["slug"] == "demo-book"
    assert track["pdfAvailable"] is True
    assert "01-chapter-1" in track["sessions"]
    assert store.get_pdf_path("demo-book").name == "demo-book.pdf"


def test_capture_upsert_extracts_sentence_infers_chapter_and_updates_note(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    item = store.upsert_capture(
        slug="demo-book",
        session_id="02-chapter-2",
        term="orthogonality",
        page=2,
        note="architecture term",
        rects=[{"x": 0.1, "y": 0.2, "w": 0.12, "h": 0.02}],
    )
    assert item["id"] == "demo-book:p2:orthogonality"
    assert item["chapter"] == 2
    assert item["source"] == "live-app"
    assert "Good systems embrace orthogonality" in item["contextSentence"]
    assert len(item["rects"]) == 1

    # Re-upsert preserves curated status while updating note
    cap_file = tmp_path / "tracks" / "demo-book" / "sessions" / "02-chapter-2" / "captures.json"
    raw = json.loads(cap_file.read_text(encoding="utf-8"))
    raw["captures"][0]["status"] = "curated"
    cap_file.write_text(json.dumps(raw), encoding="utf-8")

    updated = store.upsert_capture(
        slug="demo-book",
        session_id="02-chapter-2",
        term="orthogonality",
        page=2,
        note="updated note",
        rects=[{"x": 0.1, "y": 0.2, "w": 0.12, "h": 0.02}],
    )
    assert updated["status"] == "curated"
    assert updated["note"] == "updated note"

    patched = store.patch_capture("demo-book", "02-chapter-2", item["id"], note="patched note")
    assert patched["note"] == "patched note"

    deleted = store.delete_capture("demo-book", "02-chapter-2", item["id"])
    assert deleted is True
    assert store.get_captures("demo-book", "02-chapter-2")["captures"] == []


def test_lookup_checks_glossary_first_then_offline_fallback(tmp_path: Path):
    def failing_fetcher(_word: str) -> dict | None:
        raise TimeoutError("offline")

    store = ReaderStore(_seed_reader_repo(tmp_path), dictionary_fetcher=failing_fetcher)
    local_hit = store.lookup_word("demo-book", "Agency")
    assert local_hit["source"] == "glossary"
    assert local_hit["arabicHint"] == "القدرة على أخذ زمام المبادرة"

    offline_miss = store.lookup_word("demo-book", "orthogonality")
    assert offline_miss["source"] == "offline"
    assert offline_miss["term"] == "orthogonality"


def test_rejects_path_traversal_identifiers(tmp_path: Path):
    store = ReaderStore(_seed_reader_repo(tmp_path))
    with pytest.raises(InvalidIdentifierError):
        store.get_captures("../etc", "01-chapter-1")
    with pytest.raises(InvalidIdentifierError):
        store.get_captures("demo-book", "../../evil")
```

- [ ] **Step 2: Run tests to verify failure**

Run: `uv run pytest tests/test_reader_store.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.reader_store'`.

- [ ] **Step 3: Implement `scripts/reader_store.py`**

Implement `ReaderStore` with:
- Strict identifier regex `^[a-z0-9][a-z0-9-]*$` (`InvalidIdentifierError`) and `Path.resolve().is_relative_to(...)` guards.
- `list_tracks()` reading `cabin/config.yaml`, `book.yaml`, existing `sessions/*` directories, `pdfAvailable`, and `cabin/logs/private/reader-state.json`.
- `get_pdf_path(slug)`, `get_cards(slug)`, `get_captures(slug, session_id)`.
- `upsert_capture(...)` resolving chapter from `book.yaml` page ranges, extracting clean surrounding sentence from the PDF via `pymupdf` (reusing `_find_surrounding_sentence` and `_normalize_slug` from `scripts.extract_pdf_highlights`), preserving `"curated"` status on re-capture, validating via `scripts.schemas.validate_captures_json`, and writing atomically.
- `patch_capture(...)` and `delete_capture(...)`.
- `save_state(state)` / `load_state()` writing `.gitignore`d `cabin/logs/private/reader-state.json`.
- `lookup_word(slug, word)` checking track `vocab/glossary.json` first, then cached `dictionaryapi.dev` fetcher (`urllib.request.urlopen(..., timeout=2.0)`), catching network/JSON errors cleanly and returning `{source: "offline", ...}`.

- [ ] **Step 4: Run tests to verify pass and commit**

Run:
```bash
uv run pytest tests/test_reader_store.py -v
git add scripts/reader_store.py tests/test_reader_store.py
git commit -m "feat: add ReaderStore for live captures, PDF context, and cached lookup"
```
Expected: PASS (4 passed).

---

### Task 3: Localhost HTTP Server (`scripts/reader_app.py`)

**Files:**
- Create: `scripts/reader_app.py`
- Create: `tests/test_reader_app.py`

- [ ] **Step 1: Write failing integration tests in `tests/test_reader_app.py`**

Spin up `create_server(repo_root, host="127.0.0.1", port=0)` in a daemon thread and verify:
- `GET /api/tracks` returns 200 with registered track list.
- `GET /api/tracks/demo-book/pdf` returns 200 with `application/pdf` and `Accept-Ranges: bytes`.
- `GET /api/tracks/demo-book/pdf` with `Range: bytes=0-99` returns `206 Partial Content` with exact 100 bytes and `Content-Range`.
- `POST /api/tracks/demo-book/sessions/02-chapter-2/captures` writes validated `captures.json` on disk and returns 201.
- `PATCH` and `DELETE` on `/api/tracks/demo-book/sessions/02-chapter-2/captures/<id>` update and remove the capture on disk.
- `GET /api/lookup?book=demo-book&word=agency` returns local glossary hit.
- `POST /api/state` persists `cabin/logs/private/reader-state.json`.
- Path traversal (`GET /api/tracks/..%2Fetc/pdf`) returns 400.

- [ ] **Step 2: Run tests to verify failure**

Run: `uv run pytest tests/test_reader_app.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.reader_app'`.

- [ ] **Step 3: Implement `scripts/reader_app.py`**

Implement `create_server(repo_root, host="127.0.0.1", port=8765, reader_dir=None, dictionary_fetcher=None)` using `ThreadingHTTPServer`, clean route dispatch for all endpoints in Spec Section 4.2, HTTP `Range` byte-range streaming for PDFs, `Content-Type` mapping for `.html`/`.css`/`.js`, and CLI `main()` supporting `--port` (default `8765`), `--root`, and `--open` (opens `http://127.0.0.1:<port>` via `webbrowser.open`).

- [ ] **Step 4: Run tests to verify pass and commit**

Run:
```bash
uv run pytest tests/test_reader_app.py -v
git add scripts/reader_app.py tests/test_reader_app.py
git commit -m "feat: add localhost ReaderApp HTTP server with Range PDF streaming and capture API"
```
Expected: PASS.

---

### Task 4: Modular JetBrains-Styled PDF.js Frontend (`reader/`)

**Files:**
- Create: `reader/index.html`
- Create: `reader/styles.css`
- Create: `reader/pdf-viewer.js`
- Create: `reader/app.js`

- [ ] **Step 1: Create `reader/styles.css`**

Define:
- JetBrains dark/light CSS variables matching `templates/hub.html` and `templates/flashcard-deck.html`
- PDF reading themes on `.pdf-stage`: `theme-paper` (default), `theme-sepia` (`filter: sepia(0.32) contrast(0.96) brightness(0.97)`), `theme-dark` (`filter: invert(0.88) hue-rotate(180deg) contrast(0.95)`) applied specifically to the PDF canvas (NOT the UI chrome or highlight popover!)
- Crisp PDF.js text layer styling (transparent selectable spans aligned pixel-for-pixel over canvas)
- Persistent amber highlight overlays (`.capture-highlight`, `.capture-highlight:hover`, `.capture-highlight.is-curated` teal accent)
- Spotlight Reading Ruler overlay (top/bottom soft dim masks + clear reading window moving smoothly with cursor or keyboard)
- Zen/Presenter mode hiding sidebar (`body.zen-mode`)

- [ ] **Step 2: Create `reader/index.html`**

Build clean semantic layout:
- Sticky JetBrains top bar: Book selector, Session picker/input, Chapter jump selector, Page nav (`◀ [input] / total ▶`), Zoom controls (`-`, `%`, `+`, `Fit`), Reading Theme switcher (`Paper | Sepia | Dark`), Spotlight toggle (`🔦`), Active Reader pill, Timer pill, Zen toggle (`F`), Sidebar toggle (`B`).
- Main workspace flex container:
  - Left/Center scrollable PDF stage (`#pdfStage`) with `#pdfPageHost` (canvas + `#textLayer` + `#highlightLayer`), missing-PDF banner (`#missingPdfBanner`), and Spotlight overlay (`#spotlightOverlay`).
  - Floating Word-Capture & Lookup Popover (`#capturePopover`) positioned cleanly above/below selected text: selected term, 🔊 Listen button, IPA + Part of Speech + Definition + Arabic Hint (when in glossary), optional quick note input, `Capture Word (Enter)` button, and `Close (Esc)`.
  - Collapsible Right Sidebar (`#sessionSidebar`) with 3 tabs:
    1. **Words** (`#tabWords`): Live captured words for active session (count badge, Listen, Jump-to-page, inline note edit, delete).
    2. **Flashcards** (`#tabCards`): Current chapter cards from `cards.json` (toggle "This Chapter" vs "All", compact interactive flip card + Prev/Next + Discussion Prompt right next to the book).
    3. **Session** (`#tabSession`): Discussion Timer (2/5/10 min, Start/Pause, Reset, Mute chime) + Read-Aloud Turn Queue (editable reader names list, current reader highlight, `Next Reader ↻` button).
- Toast notification (`#toast`).
- Load `pdf-viewer.js` and `app.js` as ES modules (`/assets/app.js`).

- [ ] **Step 3: Create `reader/pdf-viewer.js`**

Export `PdfViewer` class using PDF.js 4.x ES module (`https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/build/pdf.min.mjs` + matching worker URL, with graceful error callback if offline):
- `loadDocument(pdfUrl)` with `disableRange: false` for fast Range streaming.
- `renderPage(pageNum, scale)`: renders canvas at `window.devicePixelRatio`, renders official PDF.js `TextLayer` aligned to exact viewport dimensions, and invokes highlight overlay redraw.
- `getFitWidthScale(containerWidth)` helper.
- `renderHighlights(capturesForPage, onHighlightClick)`: positions `.capture-highlight` divs using normalized `x, y, w, h` percentages so highlights track zoom changes perfectly.
- Selection helper `getSelectionPayload()`: captures `window.getSelection()` inside `#textLayer`, converts `getClientRects()` relative to `#pdfPageHost` into clamped normalized `[{x, y, w, h}]` boxes, extracts surrounding visible text fallback, and returns `{term, rects, clientRect, fallbackContext}`.

- [ ] **Step 4: Create `reader/app.js`**

Wire full live session application:
- Boot: `GET /api/tracks` → restore saved book/session/page/zoom/theme/readers from `reader-state.json` (defaulting to active track & its `currentChapter`'s `startPage`).
- Book/Session/Chapter switching: loads PDF via `PdfViewer`, loads session captures (`GET /api/tracks/<slug>/sessions/<session>/captures`), loads cards (`GET /api/tracks/<slug>/cards`), debounces `POST /api/state`.
- Selection / Popover flow: `mouseup` & `dblclick` inside `#textLayer` → opens `#capturePopover` → calls `GET /api/lookup?book=<slug>&word=<term>` → renders IPA/meaning/Arabic hint + 🔊 Listen (Audio MP3 if returned else `window.speechSynthesis`) → `Enter` or button click calls `POST .../captures`, adds amber highlight immediately, appends to Words tab, and shows toast.
- Sidebar tabs: Words (jump/listen/note `PATCH`/delete `DELETE`), Chapter Flashcards (auto-synced to current PDF page's chapter, click to flip), Discussion Timer (Web Audio soft chime), Reader Turn Queue (`Next Reader` rotates and updates header pill).
- Spotlight ruler (`L`): tracks mouse `clientY` over `#pdfStage` + `Shift+ArrowUp`/`Shift+ArrowDown` fine adjustment.
- Keyboard shortcuts (ignored when typing in inputs): `ArrowLeft`/`ArrowRight` page nav, `+`/`-` zoom, `L` spotlight, `T` timer, `F` zen mode, `B` sidebar toggle, `Escape` close popover, `Enter` capture while popover open.

- [ ] **Step 5: Commit frontend**

```bash
git add reader/
git commit -m "feat: add JetBrains-styled PDF.js Live Reader and Word-Capture frontend"
```

---

### Task 5: Update Cabin OS Docs (`AGENTS.md` & `cabin-vocab-curator`)

**Files:**
- Modify: `AGENTS.md`
- Modify: `.agents/skills/cabin-vocab-curator/SKILL.md`

- [ ] **Step 1: Add Live Reader App launch command & workflow to `AGENTS.md` and `cabin-vocab-curator/SKILL.md`**

Add to `AGENTS.md`:
- Mention `reader/` and `scripts/reader_app.py` / `scripts/reader_store.py` in Repository Map.
- Add `uv run python scripts/reader_app.py --open` under Standard CLI Commands (`# Launch Live PDF Reader & Word-Capture App for Google Meet`).

Update `.agents/skills/cabin-vocab-curator/SKILL.md`:
- Put **Live Reader App (`captures.json`)** as the primary seamless capture source alongside `extract_pdf_highlights.py highlights` and manual lists.

- [ ] **Step 2: Commit docs update**

```bash
git add AGENTS.md .agents/skills/cabin-vocab-curator/SKILL.md
git commit -m "docs: document Live Reader App launch and word-capture workflow in AGENTS.md and vocab skill"
```

---

### Task 6: Full Automated Verification & Live Browser E2E Check

**Files:**
- Verify: `tests/`, `scripts/`, `reader/`, `docs/`

- [ ] **Step 1: Run complete pytest suite & schema check**

```bash
uv run pytest -v
uv run python scripts/schemas.py --check-all
```
Expected: All tests PASS (Sub-project 1 + Sub-project 2 tests) and schema validation passes.

- [ ] **Step 2: Live browser E2E smoke test in Orca against `books/the-pragmatic-programmer.pdf`**

Start `uv run python scripts/reader_app.py --port 8765` temporarily, open `http://127.0.0.1:8765` in Orca's browser:
- Verify *The Pragmatic Programmer* PDF renders Chapter 2 (`p.73`) on canvas with text layer populated.
- Verify Paper / Sepia / Dark PDF themes switch cleanly.
- Verify Spotlight reading ruler toggles cleanly.
- Verify Words, Flashcards (shows Ch 2 cards), and Session (Timer + Reader Queue) sidebar tabs work.
- Verify zero console errors.
- Stop temporary server, close temp browser tab, remove any scratch `reader-state.json` or test capture, and verify `git status --ignored -s` is spotless and zero copyrighted/private files are tracked.

---

## Self-Review Against Spec

- **Section 2 (Architecture & File Map):** Covered in Tasks 1–4.
- **Section 3 (Top bar, PDF.js canvas + persistent highlights, Spotlight, Floating Lookup Popover, 3-tab Collapsible Sidebar):** Covered in Task 4.
- **Section 4 (`rects` schema extension + all 10 REST endpoints):** Covered in Tasks 1, 2, 3.
- **Section 5 (Localhost binding, path safety, missing PDF, offline fallback, dedupe, privacy):** Covered in Tasks 2, 3, 4.
- **Section 6 (Unit tests, HTTP integration tests, live Orca browser E2E, docs update):** Covered in Tasks 2, 3, 5, 6.
