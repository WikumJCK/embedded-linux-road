---
description: Log a study session (time, status, confidence) and journal it
argument-hint: <free text, e.g. "1.2 done 90min confidence 4, struggled with TF-A">
model: haiku
---
Parse: **$ARGUMENTS**

1. Work out the lesson/project id(s), minutes spent, new status (Not started | Learning | Needs revision | Practically completed | Interview ready), confidence 1–5, and any assessment score. Ask only if the id is ambiguous.
2. Update the tracker: `python tools/tracker.py set <id> time=+<min> status="<status>" confidence=<n>`, adding `assessment="<score>"` if one was given.
3. Append to `me/journal/<YYYY-MM-DD>.md` (create it if missing): time, what was done, blockers, wins, one thing to revisit.
4. Reply with the tracker dashboard line for XP/level/streak and one sentence of encouragement tied to their goal.
