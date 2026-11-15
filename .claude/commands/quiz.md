---
description: Spaced-repetition quiz from finished lessons and weak spots
argument-hint: "[topic or lesson id]"
model: sonnet
---
Quiz the learner on: **$ARGUMENTS** (if empty, use `python tools/tracker.py due` and `python tools/tracker.py weak`, then recently completed lessons).

- Ask **one question at a time** (6–8 total). Mix recall, "explain why", a debugging scenario, and one hands-on "what would this command show?". Base the questions on the actual lesson files in `docs/lessons/`.
- Wait for each answer. Grade it briefly (✅ / 🟡 partial / ❌), give the missing piece in 1–3 sentences, then move on.
- At the end: a score, the 2 weakest concepts, and tracker updates (`python tools/tracker.py set ... confidence=<n> assessment="<score>"`). Mark items scoring ≤50% as `Needs revision`.
- Save a short record to `me/journal/<date>.md`.
