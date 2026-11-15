#!/usr/bin/env python3
"""Create a private me/ folder for a new learner who forked this repo.

Usage: python tools/new_learner.py
Then: fill me/profile.md, drop your CV in me/cv/, and run /defend-cv or ask Claude to build your gap matrix.
"""
import shutil, subprocess, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ME = ROOT / "me"

PROFILE = """# Learner profile (private)

| | |
|---|---|
| Current role | |
| Experience | |
| Target role | |
| Timeline | fast track (10 weeks) / deep track |
| Start date | {today} (edit START in tools/tracker.py and tools/export_context.py) |
| Study budget | e.g. 2 h per weekday + weekend build |

## Hardware at home
-

## How I learn best
- Illustrations first, practical projects, not boring.
"""


def main():
    if (ME / "profile.md").exists():
        print("me/ already exists. Nothing to do.")
        return
    for d in ["cv", "library", "journal", "qa-log", "mock-results"]:
        (ME / d).mkdir(parents=True, exist_ok=True)
    (ME / "profile.md").write_text(PROFILE.format(today=dt.date.today()), encoding="utf-8")
    (ME / "gap-matrix.md").write_text("# CV skill-gap matrix (private)\n\nAsk Claude: \"read my CV in me/cv and build my gap matrix\".\n", encoding="utf-8")
    shutil.copy(ROOT / "tools" / "tracker_seed.csv", ME / "tracker.csv")
    try:
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=ME, check=True)
    except Exception:
        pass
    print("Created me/ (private, git-ignored by the public repo). Next: fill me/profile.md and add your CV to me/cv/.")


if __name__ == "__main__":
    main()
