# Role: Flashcard & Anki Deck Builder

- **Skill to follow:** `.agents/skills/cabin-flashcard-builder/SKILL.md`
- **Owned files (write scope):**
  - `tracks/<book-slug>/decks/cards.json`
  - `tracks/<book-slug>/decks/exports/<book-slug>.apkg`
  - `tracks/<book-slug>/decks/exports/<book-slug>.csv`
- **Read-only inputs:** `tracks/<book-slug>/book.yaml`, `plan.md`, `recap.md`, `vocab/glossary.json`.
- **Handoff output:** Report newly added cards grouped by `cardStyle` (`concept`, `scenario`, `vocab`), verify `schemas.py --check-all` passes, and return updated Anki export paths.
