### Task 18 — Take the docs engine out of the screen's session steps and update the flow document

**Goal:** No session runs the prompt-injection screen for a docs catalog run any more, so the screen's instructions stop describing it, and the flow document says how such a run now works from a terminal.

**Depends on:** Task 17: the session of a docs catalog run calls `flow-walker.sh run` and starts the agents it is told to start, the screen's reviewer among them. The flow host runs the screen script, undoes uncommitted ticks and commits a screened edit, on both routes.

### Targets

- `plugin/instructions/prompt_injection_screen.md`
- `plugin/docs/AUTONOMOUS_FLOW.md`

**Work:**

- [ ] `prompt_injection_screen.md` → `## The steps`: remove step 4's part for the `docs` engine alone, with its two listing commands and their outcomes, and what step 0 says about those listing calls; step 5's docs bullet; and `docs` from the script call's `--engine` values, which this file's readers now fill with `task` or `user_review`. Keep every step's number: code cites them. Keep `### The reviewer's dispatch block` and the line on its `<engine>` values byte for byte, since every setup graph cuts that block and a docs run's prompt still says `docs`.
- [ ] The same file → `## Edit and resume` and `## No override`: check that each sentence still holds for the task and user-review flows, and change nothing there that does.
- [ ] `AUTONOMOUS_FLOW.md`, the table: the row of the documentation entry point says that both routes walk the two graphs, the session through `flow-walker.sh run`; the row on `flow-walker.sh` names that use beside the planning loop's; the run summary row no longer names a closing section of the docs loop; and `terminal_walk.md` and `commit_calls.md` get their rows.
- [ ] `AUTONOMOUS_FLOW.md`, the paragraph **The documentation engine is deliberately outside this shape.** and every sentence that says what the session of a terminal flow does: except the docs catalog run where it now differs. It is asked live what a headless run parks on, it gets the end-of-run checks, its STOP, PAUSE and overload stops are the flow host's, and its closing steps are the graph's. The task and user-review statements stay.

**Verification:**

- `git grep -n 'docs' -- plugin/instructions/prompt_injection_screen.md` shows only the reviewer's block line and what applies to every engine.
- Steps 0 to 6 keep their numbers.
- Every statement about a task run, a user-review round or a headless run in `AUTONOMOUS_FLOW.md` reads as before.

**Deviations from plan:**

- `prompt_injection_screen.md` step 5 loses its split by engine with the docs bullet: the one remaining bullet, which named the task and user-review engines, is now a plain sentence. Nothing it asks for changed.
- One sentence about a docs catalog run on either route is narrowed in `AUTONOMOUS_FLOW.md`: "There is no clarification channel either" now says that its agents have none. The flow host does park such a run, and the new paragraph beside it says that the user is asked live.
