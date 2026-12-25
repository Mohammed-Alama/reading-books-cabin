---
name: cabin-flashcard-builder
description: >-
  Create and maintain understanding-first concept, scenario, and English vocab flashcards
  in cards.json, export deterministic Anki .apkg and .csv decks, and rebuild the live
  read-aloud HTML deck in docs/. Use after sessions or when adding cards for new chapters.
---

# Cabin Flashcard & Anki Deck Builder

Build flashcards that train **engineering thinking and verbal articulation** — strictly avoiding shallow rote-memorization definitions.

## Card Quality Rules

Every card added to `tracks/<book-slug>/decks/cards.json` MUST follow one of three styles (`cardStyle`):

1. **`concept`** — Explains *why* a principle works, what trade-off it makes, or when it fails.
   - Bad: *"What does DRY stand for?"*
   - Good: *"Why can two identical-looking code blocks NOT be a DRY violation?"*
2. **`scenario`** — Puts the learner in a realistic engineering situation tied to the chapter.
   - Good: *"A teammate suggests rewriting a legacy helper instead of reusing it because its API is confusing. Which Pragmatic principle explains this, and what's your fix?"*
3. **`vocab`** — Forces active spoken use of a key English term from the chapter.
   - Good: *"Explain a recent technical trade-off on your team using the word 'orthogonality' or 'entropy'."*

## Step-by-Step Procedure

1. Read `tracks/<book-slug>/book.yaml`, `tracks/<book-slug>/decks/cards.json`, and any target session `plan.md`, `recap.md`, or `vocab/glossary.json`.
2. Ensure `chapters` map in `cards.json` includes the target chapter label (e.g., `"8": "Ch 8: Before the Project"`).
3. Author new cards with unique deterministic `id`s (e.g., `ch2-s1`, `ch2-v1`, `ch8-t66`) so Anki GUIDs remain stable across future re-imports:
   - Required fields: `id`, `chapter`, `cardStyle`, `type`, `tipNumber` (`int` or `null`), `tipName`, `question`, `answer`, `discussion`, `speakerNote`, `sourceRef`, `tags`.
   - Keep `question` crisp (1–2 sentences) so it reads cleanly in Presenter Mode during Google Meet calls.
   - Keep `answer` punchy (2–4 sentences) and include an actionable `discussion` prompt for group conversation.
4. Validate, export Anki, and rebuild GitHub Pages:
   ```bash
   uv run python scripts/schemas.py --check-all
   uv run python scripts/export_anki.py --track tracks/<book-slug>
   uv run python scripts/build_site.py
   ```
5. Report: number of cards added by style, total cards in the track, and output paths (`decks/exports/<book-slug>.apkg`, `.csv`, and `docs/tracks/<book-slug>/deck.html`).

## Guardrails

- Never overwrite or renumber existing card `id`s (doing so breaks members' Anki review history).
- Never copy long verbatim excerpts from the book into card answers.
