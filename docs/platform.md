# How this platform works

```mermaid
flowchart TB
  subgraph You
    Q[Question / study session]
  end
  subgraph Claude["Claude Code (VS Code)"]
    ASK["/ask · /lesson · /quiz · /mock"]
  end
  subgraph GPT["ChatGPT Go (phone/web)"]
    P[Project with mentor instructions<br/>+ context-pack.md]
  end
  subgraph Repo["Git repo"]
    D["docs/ — public curriculum<br/>lessons · illustrations · projects"]
    M["me/ — PRIVATE memory<br/>tracker · qa-log · journal · mocks"]
    I["bridge/chatgpt/inbox"]
  end
  Q --> ASK --> D & M
  Q --> P -- "SAVE BLOCK (copy-paste)" --> I -- "/sync-chatgpt (fact-checked)" --> M
  M -- "tools/export_context.py" --> P
```

## Daily use in Claude Code
| Command | Use it when |
|---|---|
| `/week` | Start of a session: what's on today, what's due for revision, your XP |
| `/lesson 1.3` | Generate or continue a lesson |
| `/ask <question>` | Anything you're curious about. You get an illustrated answer, saved to memory |
| `/quiz [topic]` | Friday, or any time you have 10 minutes |
| `/log 2h lesson 1.2 done, confidence 3` | End of a session |
| `/mock <topic>` | Boss fights |
| `/defend-cv` | An interviewer drills your CV |
| `/sync-chatgpt` | After studying with ChatGPT |
| `/jobs` | Monthly market refresh |

## Using ChatGPT Go (no API needed)
1. In ChatGPT create a **Project** called "Embedded Linux Road". If Projects isn't available on your plan, use *Custom Instructions* instead.
2. Paste `bridge/chatgpt/project-instructions.md` into the project instructions.
3. Run `python tools/export_context.py` weekly and upload `bridge/chatgpt/context-pack.md` to the project files.
4. Study and ask questions. ChatGPT ends each answer with a **SAVE BLOCK**.
5. Copy the SAVE BLOCK into a new file in `bridge/chatgpt/inbox/` (any name), or run `python tools/inbox.py`, which saves your clipboard there.
6. Next time in Claude Code, run `/sync-chatgpt`. Claude fact-checks the answer, files it in your memory and updates the tracker.

## Viewing the site
```bash
pip install mkdocs-material
mkdocs serve        # http://127.0.0.1:8000
```

## Sharing with others
The public repo contains `docs/`, `tools/`, `.claude/` and `bridge/` templates, **never** `me/`. A new learner forks it, runs `python tools/new_learner.py`, then fills in `me/profile.md` and drops in their CV.
