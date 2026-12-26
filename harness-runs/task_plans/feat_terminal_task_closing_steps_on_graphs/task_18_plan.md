### Task 18 — Bring the shipped texts in line

**Goal:** The texts an adopter receives say that the flow host drives a typed task run to its end, and who writes each closing file.

**Depends on:** Task 8. The facts: `flow-walker.sh run` and `returned` drive a typed task run through its last ledger entry, `D`, and then apply the end-of-run checks. They hand it to the session once, at an open `E`. The flow host has the branch statistics written, and writes the improvement observations, the clarification digest and the run summary, with their commits and ticks. `done` prints `next: E` at that hand-over, and `summary:` at the end when the summary is committed. What went wrong in the interactive tests the session leaves in a scratch file, which the flow host adds to the observations. In a user-review round typed in a terminal the session still does all of this.

**Where this task stops.** The self-adopted copies under `scripts/` and `harness-runs/` are Task 23's. No graph file changes, because a change would change the digest every running task run has recorded.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header only)
- `cli/templates/scripts/run-summary.sh` (header only)
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`, `clarification_digests/README.md`, `run_summaries/README.md`

**Work:**

- [ ] `flow-walker.sh`: how far `run` and `returned` drive a task run, its one hand-over, and the keys of `done` for `task`. `run-summary.sh`: who calls `write` in a typed task run.
- [ ] `scripts/README.md`: the graphs `run` and `returned` walk with `--engine task` are all of that engine's; the entry that is the session's to flip is `E` alone.
- [ ] `flow_progress/README.md`: who flips `Ds` to `D` in a typed delivery run.
- [ ] The three other READMEs: who writes the file in a typed delivery run, and that the digest's blocks then have the driver's form. In `improvement_observations/README.md` also that such a run has the driver's sections, one per typed start, and that the file appears at the end of the run and not at its start. What each says of a user-review round keeps its text.

**Verification:**

- No line of either script below its header changed.
- `git grep -nE "(typed|started) (in|from) a terminal" -- cli/templates` finds no sentence that gives a typed delivery run's session a closing step or the flip of an entry after `E`.
- The tree guards these files select pass, each run through the single-file command.
