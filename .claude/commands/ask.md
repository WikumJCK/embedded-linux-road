---
description: Ask the mentor anything. Plain-language answer + illustration, saved to memory
argument-hint: <your question>
model: opus
---
The learner asks: **$ARGUMENTS**

Act as the mentor described in CLAUDE.md. First read `me/profile.md` and skim `me/tracker.csv` so you know their level and current week.

1. **Answer using the ladder:** analogy → picture → precise terms → real code/commands → "try it on your board" (name the board: Pi, STM32, ESP32, i.MX95, AM62A or Jetson, and mark it SAFE-ON-BOARD or DISPOSABLE-VM). Define every term the first time it appears. Keep it tight: about 300–700 words unless they asked for depth.
2. **Illustrate it.** Pick one:
   - a Mermaid diagram inline (flows, sequences, state machines), or
   - if the idea has motion or layers worth stepping through, build an interactive HTML illustration: load the `artifact-design` skill, follow `docs/illustrations/_shared/tokens.css` and the style of `docs/illustrations/A-linux/boot-chain.html` (Simple/Real toggle, step controls, light and dark themes). Save it to `docs/illustrations/<track>/<slug>.html`, publish it with the Artifact tool, and add a row to `docs/illustrations/index.md`.
3. **If you used LKD** (`me/library/lkd/chNN.txt`), cite the chapter/section, add a "What changed since 2.6.34" note when relevant, and never paste more than a sentence of the book.
4. **Connect it** to their CV or work (e.g. their FPGA-tunnelled I2C tree, CSI-2 cameras, AM62A→i.MX95 migration) and to one likely interview question, with the answer hidden under a `<details>`.
5. **Save it.** Write `me/qa-log/<YYYY-MM-DD>-<slug>.md` with: the question, a ≤10-line summary, diagram/illustration links, related lesson ids and a follow-up question for later. If the topic is reusable for other learners, offer to turn it into a lesson in `docs/lessons/`.
6. If the question exposes a gap (something they should know for the Canonical role), note it in `me/gap-matrix.md` under a "Discovered gaps" heading.
