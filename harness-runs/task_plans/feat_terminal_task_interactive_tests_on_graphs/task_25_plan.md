### Task 25 — Bring the shipped texts in line

**Goal:** The files `init` writes into an adopting repository say who runs a typed task run's interactive tests.

**The behaviour to describe.** In a task run typed in a terminal the flow host starts and stops the dev server, has each test run by an agent the session starts, commits each pass and each failed round's list, and ticks `E`. After a failed round it hands the run to the session with `next: E` and `findings: <path>`. The session fixes the findings and issues `run` again, so this can happen once per failed round. A user-review round is unchanged: it is handed over once, at `R4`, and its session runs the tests and ticks `R4`.

**Depends on:** Task 16, whose command this describes. Task 2 already added the graph's row to the scripts README.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header only)
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/qa_reviews/README.md` and `cli/templates/state-dir/scratch/README.md`

**Work:**

- [ ] `flow-walker.sh`: the paragraph on a task run's hand-over. It no longer says "once at most" for a task run, nor that the session ticks `E`.
- [ ] `scripts/README.md` and `flow_progress/README.md`: which part of a task run is the session's, the fixes of a failed round, and that the flow host flips `E`.
- [ ] `improvement_observations/README.md` and `scratch/README.md`: the session's notes file now holds what it notes while it makes the fixes. The flow host notes blocked tests, a server it could not check and three or more rounds itself. `scratch/README.md` also names the server's log and the copies of a cut tester's files.
- [ ] `qa_reviews/README.md`: who writes the merged index in which flow.

**Verification:**

- `grep -rn -i "interactive test" cli/templates/scripts/flow-walker.sh cli/templates/scripts/README.md cli/templates/state-dir` shows no sentence that gives a task run's session a step the flow host takes.
- `flow-walker.sh` changes in comment lines alone.

**Deviations from plan:** The `flow-walker.sh` header's `wait` and `done` entries under OUTPUT were corrected beside the hand-over paragraph: they left out the wait for a starting dev server and the `findings:` line, which `devscene-flow-host/README.md` → **The verbs of a run typed in a terminal** gives.
