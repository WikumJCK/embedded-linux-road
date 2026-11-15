---
description: Generate (or continue) a full 15-step lesson with an illustration
argument-hint: <lesson id like 2.3, or a topic>
model: opus
---
Write lesson **$ARGUMENTS**.

1. Find it in `docs/roadmap/fast-track-10wk.md` or `docs/roadmap/deep-track.md` (the concept list for that row is your scope). Check `me/tracker.csv` and `me/gap-matrix.md` to calibrate depth to this learner.
2. Use `docs/lessons/_template.md` and the existing week-1 lessons as the quality bar (e.g. `docs/lessons/w01/02-power-on-to-login.md`). Save the lesson to `docs/lessons/wNN/NN-slug.md`.
3. If an LKD chapter maps to it (`docs/tracks/lkd-map.md`), read the relevant part of `me/library/lkd/chNN.txt` for accuracy. Explain in your own words, cite sections, and add the "What changed since 2.6.34" box.
4. Verify kernel/Ubuntu facts against current sources (docs.kernel.org, elixir.bootlin.com, Ubuntu/Debian docs). Give direct links.
5. Include at least one picture: a Mermaid diagram, plus an interactive illustration when the concept moves or has layers (load `artifact-design`, save under `docs/illustrations/`, publish as an Artifact, add it to the gallery index, and embed it with an iframe as in lesson 1.2).
6. Practical section: use the learner's hardware, mark SAFE-ON-BOARD / DISPOSABLE-VM, and give exact commands.
7. Add the lesson to the `nav:` in `mkdocs.yml` and to `docs/lessons/index.md`. Set its tracker row to `Learning` with `python tools/tracker.py set <id> status=Learning`.
8. If the argument starts with `breakfix`, instead write a break-fix challenge in `docs/labs/`: a broken setup script, the symptom, hints that unlock one at a time, and the solution in a collapsed block.
