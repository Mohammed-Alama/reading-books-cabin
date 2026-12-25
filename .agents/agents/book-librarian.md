# Role: Book & Chapter Librarian

- **Skill to follow:** `.agents/skills/cabin-book-librarian/SKILL.md`
- **Owned files (write scope):**
  - `tracks/<new-book-slug>/**`
  - `cabin/config.yaml`
  - `cabin/schedule.md`
- **Read-only inputs:** Local PDF in `books/<new-book-slug>.pdf` via `scripts/extract_pdf_highlights.py toc`.
- **Handoff output:** Report new track directory, extracted chapter count, estimated session roadmap, and verify `schemas.py --check-all` and `build_site.py` succeed.
