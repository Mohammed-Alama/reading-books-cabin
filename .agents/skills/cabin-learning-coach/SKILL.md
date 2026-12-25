---
name: cabin-learning-coach
description: >-
  Design live read-aloud session plans for the Reading Tech Books cabin using the 5-step
  learning loop (recall warm-up, read-aloud chunks, teach-back pauses, real-world scenarios,
  and micro-takeaways) to improve both technical depth and spoken English. Use before a session
  or whenever the host asks how to structure learning for a chapter or topic.
---

# Cabin Learning & Session Prep Coach

Design engaging, active 60–90 minute live read-aloud sessions where members build **engineering judgment** and **spoken English fluency** together.

## Inputs to Gather First

1. Read `tracks/<book-slug>/book.yaml` to confirm the target chapter, title, and PDF page range.
2. Read the most recent `tracks/<book-slug>/sessions/*/recap.md` (if any) and `tracks/<book-slug>/vocab/glossary.json` to pick warm-up recall items.
3. If the local PDF exists in `books/`, inspect only the target session's page range ephemerally:
   ```bash
   uv run python scripts/extract_pdf_highlights.py pages --pdf books/<book-slug>.pdf --pages <START-END>
   ```
   Never commit raw PDF text to git. If the PDF is unavailable, build the plan from `book.yaml`, existing `cards.json`, and user notes.

## The 5-Step Live Read-Aloud Blueprint

Structure every `plan.md` around these five phases (adjust minutes for 60 or 90 min calls):

1. **Recall Warm-up (5 min):**
   - Pick 2 concept/scenario questions from the previous session (not trivial definitions).
   - Pick 3 recent English vocabulary words from `glossary.json` (if available) and ask attendees to use one in a 1-sentence standup/workplace update.
2. **Read-Aloud Chunks (25–35 min):**
   - Split the target pages into 3–5 concrete reading turns (1–2 pages or 1 sub-topic per turn).
   - Include exact PDF page numbers and clean stopping points so readers rotate smoothly.
   - Pre-spot 5–8 potentially unfamiliar or tricky-to-pronounce English words/idioms in those pages so the host knows what to highlight or pause on.
3. **Teach-Back Pauses (10–15 min):**
   - After each chunk, include 1 prompt for the reader to explain the idea in their own words (**English first, Arabic fallback allowed** to keep psychological safety high).
4. **Real-World Scenario Discussion (15 min):**
   - Include 2 realistic software-engineering scenarios tying the chapter to everyday work (code reviews, deadlines, architecture trade-offs, debugging).
   - Reference matching card IDs in `tracks/<book-slug>/decks/cards.json` when available.
5. **Micro-Takeaway Wrap-up (5 min):**
   - Close with a round-robin prompt: *"Share 1 technical idea you'll watch for this week + 1 new English word or phrase from today."*

## Output

Write `tracks/<book-slug>/sessions/<nn>-<slug>/plan.md` containing:
- Session header (Book, Chapter, PDF Pages, Target Duration, Presenter Deck link)
- Pacing table with timeboxes
- Phase-by-phase facilitator guide (Warm-up, Chunk Breakpoints, Teach-Back Prompts, Pre-Spotted English Words, Scenario Discussion, Wrap-up)
- Reminder of the host command to run after the call (`extract_pdf_highlights.py highlights` + `cabin-vocab-curator` + `cabin-flashcard-builder` + `cabin-ops-manager`).

## Guardrails

- Never copy multi-paragraph excerpts from the book into `plan.md`.
- Keep facilitator prompts concise enough to glance at during a live Google Meet call.
