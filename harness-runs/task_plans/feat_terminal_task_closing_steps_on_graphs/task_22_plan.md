### Task 22 — Say in the plugin's flow documents who closes a typed run

**Goal:** The two flow documents under `plugin/docs/` say that the flow host takes a typed task run to its end, and that the interactive tests are the session's one part.

**Depends on:** Tasks 19 to 21. The facts: after the documentation phase the flow host goes on to the branch statistics, the improvement observations, the clarification digest, the completion check and the run summary, then applies the configured end-of-run checks, and asks through the session. The task fork has no `Override D`, `J` or `L` left, and its `Override I` covers the interactive tests. In a user-review round typed in a terminal the session still does its closing steps, with no end-of-run checks.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the rows on the implementation forks, on the session's part, on the walk through `flow-walker.sh run`, and on the observations, the digest and the run summary, each with the one autonomous fork that still activates it whole.
- [ ] `AUTONOMOUS_FLOW.md`, **6. The closing phase (Phase D).** and the sections after it: who takes each closing step, that a typed task run gets the end-of-run checks, and every sentence that ends the flow host's part at the documentation phase, those on questions, pauses, the kill switch, the observations and the digest among them.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same change wherever it says who drives a typed task run.

**Verification:**

- `git grep -nE "(typed|started) (in|from) a terminal" -- plugin/docs` finds no sentence that gives a typed task run's session a step after the interactive tests.
- What the two documents say of headless runs, docs catalog runs and user-review rounds is unchanged.
- The tree guards these files select pass, each run through the single-file command.

**Deviations from plan:**

- **Assumption:** both documents listed the closing phase's dispatch-additions record as a step of every run. It now reads *"where a session runs the phase"*, because the flow host adds nothing to a prompt on either route, so only a user-review round typed in a terminal writes one there. Reversible: one clause in each document.
