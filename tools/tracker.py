#!/usr/bin/env python3
"""Progress tracker for Embedded Linux Road (stdlib only).

Usage:
  python tools/tracker.py                      # dashboard: week, XP, level, streak, due revisions, focus
  python tools/tracker.py due                  # lessons due for revision today
  python tools/tracker.py week [N]             # rows for week N (default: current week)
  python tools/tracker.py set 1.2 status="Practically completed" confidence=4 time=+45 assessment="4/5"
  python tools/tracker.py weak                 # lowest-confidence / needs-revision items

Statuses: Not started | Learning | Needs revision | Practically completed | Interview ready
"""
import csv, sys, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "me" / "tracker.csv"
JOURNAL = ROOT / "me" / "journal"
START = dt.date(2026, 11, 16)          # Monday of fast-track week 1 (edit for your own start)
STATUSES = ["Not started", "Learning", "Needs revision", "Practically completed", "Interview ready"]
STATUS_XP = {"Not started": 0, "Learning": 10, "Needs revision": 15, "Practically completed": 40, "Interview ready": 60}
REVIEW_DAYS = {1: 1, 2: 2, 3: 4, 4: 7, 5: 14}   # spaced repetition by confidence
LEVELS = [(0, "Blinky"), (300, "Bootloader"), (800, "Kernel Hacker"), (1600, "Driver Author"),
          (2800, "BSP Engineer"), (4200, "Platform Architect"), (6000, "Upstream Maintainer")]


def load():
    with open(CSV, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def save(fields, rows):
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)


def today():
    return dt.date.today()


def current_week():
    return max(1, (today() - START).days // 7 + 1)


def xp(rows):
    total = 0
    for r in rows:
        total += STATUS_XP.get(r["status"], 0)
        total += int(r["time_min"] or 0) // 10
        if r["id"].startswith(("P", "BF", "OS")) and r["status"] in ("Practically completed", "Interview ready"):
            total += 60
    return total


def level(points):
    name, nxt = LEVELS[0][1], None
    for i, (need, n) in enumerate(LEVELS):
        if points >= need:
            name = n
            nxt = LEVELS[i + 1] if i + 1 < len(LEVELS) else None
    return name, nxt


def streak():
    if not JOURNAL.exists():
        return 0
    days = set()
    for p in JOURNAL.glob("*.md"):
        try:
            days.add(dt.date.fromisoformat(p.stem[:10]))
        except ValueError:
            pass
    for r in load()[1]:
        if r["last_studied"]:
            days.add(dt.date.fromisoformat(r["last_studied"]))
    d, n = today(), 0
    if d not in days:
        d -= dt.timedelta(days=1)
    while d in days:
        n += 1; d -= dt.timedelta(days=1)
    return n


def due(rows):
    t = today().isoformat()
    return [r for r in rows if r["revision_date"] and r["revision_date"] <= t and r["status"] != "Interview ready"]


def bar(n, total, width=24):
    filled = round(width * n / total) if total else 0
    return "#" * filled + "." * (width - filled)


def dashboard():
    fields, rows = load()
    wk = current_week()
    pts = xp(rows); lv, nxt = level(pts)
    print(f"\n  EMBEDDED LINUX ROAD   week {wk}/10   {today():%a %d %b %Y}")
    print(f"  XP {pts}  ·  level: {lv}" + (f"  (next: {nxt[1]} at {nxt[0]})" if nxt else ""))
    print(f"  streak: {streak()} day(s)\n")
    for s in STATUSES:
        n = sum(r["status"] == s for r in rows)
        print(f"  {s:<22} {bar(n, len(rows))} {n}")
    mins = sum(int(r["time_min"] or 0) for r in rows)
    print(f"\n  total study time: {mins // 60} h {mins % 60} min")
    this = [r for r in rows if r["week"] == str(min(wk, 10))]
    print(f"\n  This week ({this[0]['topic'] if this else '-'}):")
    for r in this:
        mark = {"Not started": " ", "Learning": "~", "Needs revision": "!", "Practically completed": "+", "Interview ready": "*"}[r["status"]]
        print(f"   [{mark}] {r['id']:<5} {r['lesson']}  ({r['priority']})")
    d = due(rows)
    if d:
        print("\n  Due for revision:")
        for r in d:
            print(f"   - {r['id']} {r['lesson']} (confidence {r['confidence']})")
    print()


def set_row(lesson_id, kvs):
    fields, rows = load()
    row = next((r for r in rows if r["id"] == lesson_id), None)
    if row is None:
        sys.exit(f"No lesson with id {lesson_id}")
    for kv in kvs:
        k, v = kv.split("=", 1)
        k = {"time": "time_min"}.get(k, k)
        if k == "time_min" and v.startswith("+"):
            v = str(int(row["time_min"] or 0) + int(v[1:]))
        if k == "status" and v not in STATUSES:
            sys.exit(f"status must be one of {STATUSES}")
        if k not in fields:
            sys.exit(f"unknown field {k}; fields: {fields}")
        row[k] = v
    row["last_studied"] = today().isoformat()
    if row["confidence"]:
        days = REVIEW_DAYS.get(int(row["confidence"]), 7)
        row["revision_date"] = (today() + dt.timedelta(days=days)).isoformat()
    save(fields, rows)
    print(f"updated {lesson_id}: {row['status']}, conf {row['confidence']}, {row['time_min']} min, revise {row['revision_date']}")


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not CSV.exists():
        sys.exit("me/tracker.csv not found. Run: python tools/new_learner.py")
    if not argv:
        return dashboard()
    cmd = argv[0]
    fields, rows = load()
    if cmd == "due":
        for r in due(rows):
            print(f"{r['id']}\t{r['lesson']}\tconf={r['confidence']}\trevise={r['revision_date']}")
    elif cmd == "week":
        wk = argv[1] if len(argv) > 1 else str(min(current_week(), 10))
        for r in rows:
            if r["week"] == wk:
                print(f"{r['id']}\t{r['status']}\t{r['priority']}\t{r['lesson']}")
    elif cmd == "weak":
        weak = [r for r in rows if r["status"] == "Needs revision" or (r["confidence"] and int(r["confidence"]) <= 2)]
        for r in sorted(weak, key=lambda r: (r["confidence"] or "9")):
            print(f"{r['id']}\tconf={r['confidence'] or '-'}\t{r['status']}\t{r['lesson']}")
    elif cmd == "set":
        set_row(argv[1], argv[2:])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
