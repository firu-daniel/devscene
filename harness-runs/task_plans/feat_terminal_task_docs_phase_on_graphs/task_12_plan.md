### Task 12 — Bring the shipped texts in line

**Goal:** The texts an adopter receives say how far the flow host drives a typed task run, and who does its documentation phase.

**Depends on:** Task 6. The facts: `flow-walker.sh run` and `returned` drive a typed task run until the ledger's `Dd` is resolved. They hand it to the session at an open `E`, and at the first open entry after `Dd`. The flow host makes the survey, keeps the target list, has each document written and reviewed, commits, and ticks `Dd`. What a headless run parks on is asked in the terminal, and so is a change of the user's in a file the phase would put back or commit. In a user-review round started from a terminal the session still does the phase.

**Where this task stops.** The self-adopted copies under `scripts/` and `harness-runs/` are Task 16's. No graph file changes: the description of `flows/task_docs_survey.graph.json` calls the run driver its only reader, and stays, because a change would change the digest every running task run has recorded.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header only)
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`

**Work:**

- [ ] `flow-walker.sh`: how far `run` and `returned` drive a task run, and where it is handed over the second time.
- [ ] `scripts/README.md`: the list of graphs `run` and `returned` walk with `--engine task` gains `flows/task_docs_survey.graph.json`; the entries that are the session's to flip start after `Dd`.
- [ ] `docs_catalog/README.md`: who writes the target list, the register and the documents of a delivery run typed in a terminal, that the run asks before it touches a change of yours there, and that a box ticked by hand is asked about, except on the document the run has already had written and not yet committed: there the run takes the tick for its own and may commit the document without the review or revision still owed. What it says of a user-review round keeps its text.
- [ ] `flow_progress/README.md`: who flips `Dd` and the entries after it in a typed delivery run, and when `Dd` becomes `[-]` there.

**Verification:**

- No line of the script below its header changed.
- `git grep -nE "(typed|started) (in|from) a terminal" -- cli/templates` finds no sentence that gives a typed delivery run's session the survey, the list, a document or the flip of `Dd`.
- The tree guards these files select pass, each run through the single-file command.
