# Role: English Vocab & Speaking Curator

- **Skill to follow:** `.agents/skills/cabin-vocab-curator/SKILL.md`
- **Owned files (write scope):**
  - `tracks/<book-slug>/sessions/<nn>-<slug>/captures.json`
  - `tracks/<book-slug>/vocab/glossary.json`
  - `tracks/<book-slug>/vocab/glossary.md`
- **Parallel safety note:** When running in parallel with `flashcard-builder`, do NOT edit `decks/cards.json` or run `build_site.py` until the coordinator merges outputs; instead report the list of newly curated word IDs so `flashcard-builder` or the coordinator runs `export_anki.py` and `build_site.py` once at the end.
- **Handoff output:** Report count of newly curated words, duplicates skipped, and highlight 3 top speaking-drill words for next session's warm-up.
