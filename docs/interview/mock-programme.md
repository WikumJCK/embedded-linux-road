# Mock interview programme ("boss fights")

| Boss fight | Week | Command | Format | Pass mark |
|---|---|---|---|---|
| #1 | 2 | `/mock linux-fundamentals+packaging` | 30 min, 8 questions | 6/10 |
| #2 | 4 | `/mock kernel-drivers+snaps` | 40 min, includes a whiteboard driver sketch | 6/10 |
| #3 | 6 | `/mock performance` | 45 min, 2 scenarios + tool questions | 7/10 |
| #4 | 8 | `/mock networking+security` | 40 min | 7/10 |
| Gauntlet | 10 | `/defend-cv`, `/mock full`, `/mock system-design` | 90 min each | 8/10 |

## How a mock works
1. Claude acts as the Canonical interviewer: it asks one question at a time and probes your answers ("why?", "what if?").
2. You answer in the chat in your own words (a quick voice-to-text answer is fine).
3. At the end you get a scorecard: technical accuracy, depth, structure, communication, honesty about limits. You also get model answers and 3 focus items.
4. The result is saved to `me/mock-results/YYYY-MM-DD-topic.md`, and weak topics are flagged in the tracker as *Needs revision*.

## About Canonical's process (prepare for it)
Canonical's hiring is known for a long **written interview** (detailed questions about your education, achievements and motivation), followed by several technical and cultural interview rounds. Treat the written part as a portfolio piece: draft it early (week 7), polish it in week 10. Specific, measurable, honest answers win.

## Behavioural stories (STAR), to prepare by week 9
1. **Hardest bring-up bug:** for example, the CSI-2 camera not detected (power sequencing / MCLK / reset GPIO).
2. **Migration under pressure:** AM62A → i.MX95.
3. **Leading and teaching:** a time you led a team, ran a workshop or mentored someone.
4. **A time you were wrong**, and what you changed.
5. **A customer-style engagement:** freelance work, from requirements to handover.
