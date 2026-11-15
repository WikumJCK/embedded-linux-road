#!/usr/bin/env python3
"""Save a ChatGPT SAVE BLOCK (or any answer) into bridge/chatgpt/inbox/ for /sync-chatgpt.

Usage:
  python tools/inbox.py                 # saves your clipboard (Windows/macOS/Linux)
  python tools/inbox.py "topic words"   # same, with a topic for the filename
  python tools/inbox.py - < answer.md   # read from stdin
"""
import sys, re, subprocess, datetime as dt
from pathlib import Path

INBOX = Path(__file__).resolve().parent.parent / "bridge" / "chatgpt" / "inbox"


def clipboard():
    for cmd in (["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"], ["pbpaste"],
                ["xclip", "-o", "-selection", "clipboard"], ["wl-paste"]):
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=10)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    sys.exit("Could not read the clipboard. Use: python tools/inbox.py - < file.md")


def main():
    args = sys.argv[1:]
    text = sys.stdin.read() if args[:1] == ["-"] else clipboard()
    topic = " ".join(a for a in args if a != "-")
    if not topic:
        m = re.search(r"(?im)^\s*(?:#+\s*)?(?:topic|question)\s*[:\-]\s*(.+)$", text)
        topic = m.group(1) if m else text.strip().splitlines()[0][:60]
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:50] or "note"
    INBOX.mkdir(parents=True, exist_ok=True)
    path = INBOX / f"{dt.datetime.now():%Y-%m-%d-%H%M}-{slug}.md"
    path.write_text(text.strip() + "\n", encoding="utf-8")
    print(f"saved {path.name} ({len(text):,} chars). Run /sync-chatgpt in Claude Code to file it.")


if __name__ == "__main__":
    main()
