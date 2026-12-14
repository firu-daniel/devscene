### Task 22 — Describe the observations file and its row in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` up to the nine-row table and the file that is written while a drive runs.

**Depends on:**

- Tasks 7 and 8: `host/machine_paths.py` and `host/observations.py`.
- Tasks 9 and 11: the record `observations.json` beside the node streams, the live session table, and `finish()` at the end of every drive.
- Tasks 15 to 19: `records/unit_commits.py`, `host/closing_observations.py`, `host/entry_ticks.py`, `host/observations_step.py`, `host/single_row.py`, `host/observations_run.py`.
- Task 20: `OBSERVATIONS_PHASE`, the flow `task_improvement_observations`, owning `Do`, narrating `[obs-drive] `.

Read those modules' docstrings before writing; the README states nothing they do not.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The phase table.** Add the row after the statistics row, with its resolved check, which is the statistics row's. The hand-off after a `pass` is now `Dc`, once both rows ran in the same drive; `Dd` first when the docs entry is open.
- [ ] **What the driver writes.** Replace the line citing `Observations.flush`: the file is created after the branch check, written at each change, and committed at the end of the drive, and by the observations row with `Do` ticked. Add the record to the bullet on the `.planning/` directory: what it holds, why it is there, and when it is removed.
- [ ] **The module lists.** The `## The layers` rows and the `host` and `records` bullets gain the new modules, one clause each. Say there that a failed write or a refused commit is logged and ticked, and that only a refused tick parks.
- [ ] **The checks and the log.** Checks 11, 14 and 15 name the new graph, `OBSERVATIONS_FUNCTIONS`, `tick_observations` and `Do`. The run-log bullet and the `--log` row gain `[obs-drive] `.

**Verification:**

- `git grep -n "Observations.flush" -- devscene-flow-host` prints nothing.
- Every line that lists `[stats-drive] ` also lists `[obs-drive] `: compare `grep -n "stats-drive" devscene-flow-host/README.md` with `grep -n "obs-drive" devscene-flow-host/README.md`.
