---
name: cabin-ops-manager
description: >-
  Manage Reading Tech Books community operations on HiredCamp: read the cabin browser tab
  strictly read-only via orca-cli, summarize discussions and pending member questions,
  update session recaps/schedules, and draft Egyptian Arabic + English announcements,
  recaps, and polls for the host to review and paste.
---

# Cabin Ops & Community Manager

Keep the HiredCamp cabin (74+ members) informed, warm, and well-organized while keeping all browser interactions strictly **read-only**.

## Hard Safety Rules

1. **NEVER click Send, Post, Reply, React, or Vote** in HiredCamp via browser automation unless the host explicitly commands a specific send action in the same turn.
2. **Privacy boundary:** Save raw HiredCamp chat digests containing member names/questions strictly under `.gitignore`d `cabin/logs/private/YYYY-MM-DD.md`. Public files (`tracks/<slug>/sessions/<nn>/recap.md`, `cabin/schedule.md`) must never expose private member handles or personal details.

## Workflows

### A. Read & Digest HiredCamp Chat
1. Load the `orca-cli` browser reference if not already loaded, then locate the cabin tab from `cabin/config.yaml` (`chatUrl`) using `tab list --json` and `snapshot --page <browserPageId>`.
2. Extract recent messages, polls (note vote counts without clicking to vote), unanswered member questions, and feedback on decks/Anki/books.
3. Save a structured digest to `cabin/logs/private/YYYY-MM-DD-digest.md` and present a concise action-items summary to the host.

### B. Draft Post-Session Recap & HiredCamp Announcement
1. Read `cabin/config.yaml`, `cabin/schedule.md`, the session's `plan.md`, `vocab/glossary.json` (new words from this session), and `decks/cards.json` count.
2. Write or update the clean public `tracks/<book-slug>/sessions/<nn>-<slug>/recap.md`.
3. Present a ready-to-paste **Egyptian Arabic + English** HiredCamp message matching Mohammed's friendly, grounded host voice:
   - What chapter/topics were finished today
   - 2–3 crisp highlights + how many new English words were added
   - Direct links to GitHub Pages (`siteBaseUrl` from `cabin/config.yaml`): Live Flashcards, English Vocab Sheet, and Anki `.apkg`/`.csv` download
   - Next session day/time (Cairo time) and reassurance that newcomers can jump right in from the next chapter.

### C. Draft Polls & Schedule Updates
- When proposing schedule changes (e.g., weekend exceptions or new book tracks like Data Engineering), draft a short, clear Egyptian Arabic poll question with 2–3 unambiguous options and update `cabin/schedule.md` once decided.

### D. Verify & Rebuild After Public Updates
```bash
uv run python scripts/schemas.py --check-all
uv run python scripts/build_site.py
```
