# The irreplaceable engineer

AI can write a driver skeleton, explain `task_struct` and draft a `debian/control`. Here is what it **can't** do, which is where you should become excellent.

## 1. Touch reality
AI can't hold a probe. The engineer who puts a logic analyzer on the bus, sees clock stretching break a transaction, and connects it to a DT property is worth five who can only read logs.
**Practise:** every driver project includes a waveform capture. Keep a "scope gallery" in your portfolio.

## 2. Root-cause the weird stuff
Real failures sit *between* layers: the camera works cold but not warm; boot is 3 s slower on one batch of boards. You need a mental model of the whole stack (CPU → kernel → userspace) plus the discipline of the scientific method.
**Practise:** break-fix Sundays; write a post-mortem for each.

## 3. Own the judgement
"Yocto or Ubuntu Core for this customer?" "Ship now with a workaround, or fix the driver upstream?" Trade-offs depend on people, budgets and risk. AI suggests options; engineers decide and stand behind the decision.
**Practise:** an architecture decision record (ADR) for each project: context, options, decision, consequences.

## 4. Earn public trust
Upstream commits, mailing-list reviews, conference talks, a blog people cite. Reputation compounds, and it can't be generated.
**Practise:** the [open-source ladder](../opensource/index.md); a teach-back post every two weeks.

## 5. Lead people and customers
Canonical's role says "technical lead on complex customer engagements". Listening, explaining clearly, saying "I don't know yet, here's how I'll find out", and mentoring juniors are human skills.
**Practise:** turn lessons from this site into short talks or workshops. Teaching is the fastest way to find the gaps in your own understanding.

## 6. Use AI as a power tool, not a crutch
Use Claude/ChatGPT to speed up the boring parts (boilerplate, first drafts, explaining a man page). **Always verify** against source code and real hardware. The engineers who thrive will be the ones who direct AI well *because* they understand the fundamentals.
