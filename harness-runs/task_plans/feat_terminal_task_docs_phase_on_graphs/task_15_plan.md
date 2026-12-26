### Task 15 — Say in the plugin's flow documents who runs a typed run's docs phase

**Goal:** The two flow documents under `plugin/docs/` say that the flow host runs the documentation phase of a typed task run, and that the closing steps after it are the session's.

**Depends on:** Tasks 13 and 14. The facts: after the gates the flow host goes straight on to the documentation phase. It surveys, keeps the target list, has each document written and reviewed, commits, pushes and ticks `Dd`, and asks through the session. `## Override H` is gone from `plan_orchestration_instructions_autonomous.md`; the user-review fork keeps its own. In a user-review round started from a terminal, the session still runs the phase itself.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the rows on the walk through `flow-walker.sh run`, on the session's part and on the docs phase inside the code flows, which one autonomous fork now activates.
- [ ] `AUTONOMOUS_FLOW.md`, **6. The closing phase (Phase D).** and the sections after it: who takes the docs phase and who the steps after it, and every sentence that ends the flow host's part of a typed task run at the gates, those on questions, pauses and the kill switch among them. A docs phase found off is asked about in a typed task run too.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same change wherever it says who drives a typed task run.

**Verification:**

- `git grep -nE "(typed|started) (in|from) a terminal" -- plugin/docs` finds no sentence that gives a typed task run's session the survey, a document or `Dd`.
- What the two documents say of headless runs, docs catalog runs and user-review rounds is unchanged.
- The tree guards these files select pass, each run through the single-file command.
