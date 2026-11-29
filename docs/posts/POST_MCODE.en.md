# Thread for X — nine weeks with MiniMax Code, measured

> Suggested use: one main post plus chained replies. Each `[POST n]` block is a tweet
> or a reply. Leave room to attach demos and captures in each one.
> Figures verified against the local session store (55 work sessions, 7,600 tool calls,
> 0 timeouts inside a work session) — see `REPORTE_ERA_MCODE.md`.
> Post the link to the repository, not the raw numbers, so the thread stays readable.

---

## [POST 1 — hook]

Nine weeks of MiniMax Code, measured from the agent's own session store. Not a
benchmark, not a testimonial: 55 work sessions, 7,600 tool calls and 491 files, every
number regenerable with one script.

Here is what actually happened, including the part that hurt. 🧵

*Attach: `vistera/shots/vistera-demo.mp4` — 65s, ready as is.*

---

## [POST 2 — what it built]

The work was not toy prompts. It was audits of real repos, a tactics game that runs
entirely in the browser, a board game published on itch.io, a Rust graph engine with a
3D viewer, and a reverse engineering report of the Left 4 Dead 2 engine.

The full inventory of all 55 sessions is in the repo, with session ids so the counts
can be checked.

*Attach: `demo/graphium-demo.mp4` — 63s.*

---

## [POST 3 — the harness is stable]

The number I did not expect: **zero timeouts** inside a work session across the whole
window. The 3.5% error rate is mostly `grep` returning nothing and tests failing on
purpose.

The agent recovered from every one of them without a session dying. That is what
"the loop held" means in practice.

---

## [POST 4 — what it changed in my workflow]

The last three weeks, the briefs stopped asking questions and started giving
constraints: work only in this worktree, only these files, nobody can answer you, pick
the simplest option and note it.

That mode is where the agent is worth the most. The economic graph analysis finished in
32 tool calls and 2 files; the TSM valuation texts in 78 tool calls and 4 files. No
interruptions, finished deliverables.

*Attach: a short capture of the grafo económico L0 run or the TSM texts branch.*

---

## [POST 5 — the honest part: the balance killed more sessions than the model did]

18 of 55 sessions recorded `insufficient balance (1008)`. In 15 of them that error was
the terminal state. The work on disk survived; the session did not, and the next one
had to restart from the prompt.

That is my number one request to the team: a top-up should resume the session, not
end it.

---

## [POST 6 — the other asks]

Three smaller ones, all measured:

- A per-session consumption counter. The store keeps no token or credit cost, so the
  only cost signal I have is the error itself.
- An editor that re-anchors. 46 edit failures were anchor problems; recovering cost
  an extra read every time.
- A fallback when the runtime host cannot prompt for permission. 21 tool calls died on
  `HOST_CAPABILITY_UNAVAILABLE` with no retry.

---

## [POST 7 — close]

Nine weeks, one account, one model family. Not a benchmark against anything, just a
worked example of what a repo looks like when an agent works in it for two months.

If you build with MiniMax Code and want to compare notes on what worked, the numbers
are all in the repo and every figure has the command that reproduces it.

*Attach: a collage of the period's deliverables — VÍSPERA, CARCOSA, mesa-de-rol,
Graphium, the L4D2 report.*
