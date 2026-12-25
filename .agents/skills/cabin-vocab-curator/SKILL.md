---
name: cabin-vocab-curator
description: >-
  Extract newly marked English words from highlighted local PDFs, live reader captures.json,
  or raw word lists, and curate pronunciation, plain-English meanings, Arabic anchors,
  workplace examples, and speaking prompts in glossary.json and glossary.md. Use after a
  reading session or whenever preparing English vocabulary material for the cabin.
---

# Cabin English Vocab & Speaking Curator

Turn unfamiliar English words encountered during live read-aloud sessions into practical **active-speaking** material — never dry dictionary dumps.

## Step 1: Collect Raw Captures

Support any of three input paths:
1. **Live Reader App `captures.json` inbox (default during calls):** During Google Meet sessions run `uv run python scripts/reader_app.py --open` — every highlighted word/idiom saves directly into `tracks/<book-slug>/sessions/<nn-slug>/captures.json` with `source: "live-app"`, `status: "new"`, page number, highlight `rects`, and full surrounding sentence. Read that file and process items where `status == "new"`.
2. **Highlighted local PDF (fallback for external PDF viewers):**
   ```bash
   uv run python scripts/extract_pdf_highlights.py highlights \
     --pdf books/<book-slug>.pdf --book <book-slug> --chapter <N> \
     --session <nn-slug> --pages <START-END> \
     --out tracks/<book-slug>/sessions/<nn-slug>/captures.json
   ```
   If the script reports `0 annotations found`, tell the host clearly and ask for a manual word list.
3. **Manual word list pasted by the host:** normalize each word into `tracks/<book-slug>/sessions/<nn-slug>/captures.json` with `source: "manual"` and `status: "new"` (fetching single-sentence book context via `extract_pdf_highlights.py pages` if page numbers are given).

## Step 2: Curate Into `tracks/<book-slug>/vocab/glossary.json`

For each `"new"` capture (deduplicating against existing `entries` by normalized `term`):
- `id`: `<book-slug>:vocab:<normalized-term>`
- `term`: clean base word or idiom (preserve phrasing for idioms like `"boiled frog"` or `"rule of thumb"`)
- `ipa`: accurate General American IPA (e.g. `"/ɔːrˌθɒɡ.əˈnæl.ə.ti/"`)
- `syllables`: clear stress-capitalized pronunciation cue (e.g. `"or-thog-o-NAL-i-ty"`)
- `partOfSpeech`: `noun` | `verb` | `adjective` | `adverb` | `idiom` | `phrase`
- `simpleMeaning`: 1 crisp plain-English sentence a B1/B2 developer immediately grasps
- `arabicHint`: concise natural Arabic meaning (Egyptian/MSA clarity, 2–6 words)
- `bookContext`: 1 short sentence from the book showing how the author used it (never a full paragraph)
- `workplaceExample`: 1 realistic software-engineering sentence (standup, PR review, RFC, or architecture discussion)
- `speakingPrompt`: 1 open-ended question forcing the learner to *speak* the word aloud in their own context
- `chapter`, `page`, `sessionId`, `tags` (1–3 lowercase tags)

After adding each entry to `glossary.json`, update that capture's `status` from `"new"` to `"curated"` in `captures.json`.

## Step 3: Regenerate `tracks/<book-slug>/vocab/glossary.md`

Render a clean Markdown study sheet grouped by chapter/session so members can read it directly on GitHub or paste into Notion.

## Step 4: Validate, Export & Rebuild

```bash
uv run python scripts/schemas.py --check-all
uv run python scripts/export_anki.py --track tracks/<book-slug>
uv run python scripts/build_site.py
```

Report how many new words were curated, any skipped/duplicate terms, and the updated paths (`vocab/glossary.md`, `docs/tracks/<book-slug>/vocab.html`, and Anki exports).
