# Embedded Linux Road

A practical, illustrated learning platform for becoming a senior **Embedded Linux / BSP / Linux platform** engineer, from CPU architecture up to Ubuntu on new silicon. It's built to run with Claude Code (mentor commands) and works alongside ChatGPT (no API needed).

- **Read it as a website:** `pip install mkdocs-material && mkdocs serve`, then open http://127.0.0.1:8000
- **Start here:** [docs/index.md](docs/index.md) → [10-week fast track](docs/roadmap/fast-track-10wk.md)
- **How the platform works:** [docs/platform.md](docs/platform.md)

## Use it yourself
1. Fork or clone this repo.
2. `python tools/new_learner.py`. This creates your private `me/` folder (git-ignored here; it's its own repo).
3. Fill in `me/profile.md`, put your CV in `me/cv/`, and open the folder in VS Code with Claude Code.
4. Ask Claude: *"Read my CV and build my gap matrix"*, then run `/week`.

## Layout
| Path | What |
|---|---|
| `docs/` | curriculum: roadmap, lessons, labs, projects, interactive illustrations, interview bank |
| `.claude/commands/` | `/ask` `/lesson` `/week` `/log` `/quiz` `/mock` `/defend-cv` `/sync-chatgpt` `/jobs` |
| `tools/` | tracker (XP, streak, spaced repetition), ChatGPT context export, inbox helper |
| `bridge/chatgpt/` | instructions for using ChatGPT as a second mentor |
| `me/` | **private**: never committed to the public repo |

## Copyright note
Lessons reference books (e.g. *Linux Kernel Development* by Robert Love) by chapter and section, and explain the ideas in original words and illustrations. Bring your own copy of any book. No book content is distributed here.
