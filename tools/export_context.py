#!/usr/bin/env python3
"""Build bridge/chatgpt/context-pack.md: a compact snapshot of the learner for ChatGPT.

Upload the result to your ChatGPT Project's files once a week (or after big progress).
Stdlib only. Usage: python tools/export_context.py
"""
import csv, re, datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ME = ROOT / "me"
OUT = ROOT / "bridge" / "chatgpt" / "context-pack.md"
START = dt.date(2026, 11, 16)
LIMIT = 24_000  # characters; keeps the pack small enough for ChatGPT to read fully


def read(p, n=None):
    try:
        t = p.read_text(encoding="utf-8")
        return t if n is None else t[:n]
    except FileNotFoundError:
        return ""


def week_section(week):
    ft = read(ROOT / "docs" / "roadmap" / "fast-track-10wk.md")
    m = re.search(rf"^## Week {week}:.*?(?=^## Week |\Z|^---)", ft, re.S | re.M)
    return m.group(0).strip() if m else "(see fast track)"


def tracker_summary():
    p = ME / "tracker.csv"
    if not p.exists():
        return "(no tracker)"
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    weak = [r for r in rows if r["status"] == "Needs revision" or (r["confidence"] and int(r["confidence"]) <= 2)]
    done = [r for r in rows if r["status"] in ("Practically completed", "Interview ready")]
    lines = ["Status counts: " + ", ".join(f"{k}: {v}" for k, v in counts.items())]
    lines.append("Completed: " + (", ".join(f"{r['id']} {r['lesson']}" for r in done) or "none yet"))
    lines.append("Weak spots (teach these more slowly, quiz me on them): " +
                 (", ".join(f"{r['id']} {r['lesson']} (conf {r['confidence'] or '?'})" for r in weak) or "none flagged"))
    return "\n".join("- " + l for l in lines)


def recent(folder, k, n_chars):
    files = sorted((ME / folder).glob("*.md"), reverse=True)[:k]
    return "\n\n".join(f"### {f.stem}\n{read(f, n_chars).strip()}" for f in files) or "(none yet)"


def claims():
    gm = read(ME / "gap-matrix.md")
    m = re.search(r"## 2\. Claims.*?(?=^## 3\.)", gm, re.S | re.M)
    return m.group(0).strip() if m else ""


def main():
    week = max(1, min(10, (dt.date.today() - START).days // 7 + 1))
    profile = read(ME / "profile.md")
    profile = re.sub(r"\| Tools.*?\n", "", profile)  # trim noise
    pack = f"""# Context pack: Embedded Linux Road learner
Generated {dt.date.today().isoformat()} · Fast-track week {week}/10
(Read this whole file before answering. It is the learner's current state; the project instructions say how to teach.)

## Learner profile
{profile.strip()}

## Progress
{tracker_summary()}

## This week's plan
{week_section(week)}

## CV claims the learner must be able to defend
{claims()}

## Recent questions asked (most recent first)
{recent('qa-log', 8, 600)}

## Recent journal entries
{recent('journal', 3, 800)}
"""
    if len(pack) > LIMIT:
        pack = pack[:LIMIT] + "\n\n(...truncated)\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(pack, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(pack):,} chars). Upload it to your ChatGPT Project.")


if __name__ == "__main__":
    main()
