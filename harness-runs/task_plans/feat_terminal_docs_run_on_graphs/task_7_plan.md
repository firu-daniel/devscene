### Task 7 — Continue a docs drive in the engine and share the drive's end

**Goal:** Let `run_engine` take up a docs drive in the middle, at the row whose agent has returned, screen an edited checklist again, and let the run driver and the terminal command end a drive through one function.

**Depends on:** Task 4 (`SetupRequest.terminal`, `RowRequest.terminal`, and a resumed row that continues its saved walk); Task 5 (`ChecklistEdited`, raised out of the documents row when the checklist changed since the screen); and Task 6 (`EndOfRunRequest.users_checkout`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/drive_end.py` (new)
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_drive_end.py` (new)
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `EngineRequest` gains `terminal: TerminalDrive | None = None`, handed to the setup row and, through `_single_row_request`, to the documents row. It is accepted on the `docs` engine only; another engine with one is a `ValueError`, since those flows are later branches' work.
- [ ] A drive that resumes takes none of the start's steps again: no kill-switch or STOP exit before the returned answer is recorded, no held-push check, no ticks opened again, and no setup row when the documents row is the one that resumes. A resumed documents row's saved walk is not discarded. The branch check stays. A resumed setup row that passes goes on to a documents row started fresh, as a headless drive does.
- [ ] `ChecklistEdited` out of the documents row, with a `terminal`, narrates that the checklist changed and starts the docs rows again in the same call: ticks no commit holds are opened, the setup row screens the edit and commits it, and the documents row takes its next step from disk. The progress record keeps the work already done on the current entry.
- [ ] `drive_end.py` → `end_drive(outcome, *, worktree, main_repo, state_dir, branch, environ, drive_narrate, checks_narrate, users_checkout=False) -> EngineOutcome`: what `run_driver.py` → `_drive` does after a hand-off, moved as it is. The held-push check, the end-of-run step, then the held-push check once more, with the consumed indices joined without duplicates. `run_driver.py` calls it and keeps its stdout, statuses and log lines byte for byte.
- [ ] `AgentsNeeded` passes `run_engine` unchanged, and `_committing_reports` makes no commit on the way. Update the docstrings of the three modules.

**Verification:**

- `test_engine_run.py`, new cases with fake rows: a resumed setup row, then a fresh documents row; a resumed documents row with no setup row, no push call and its walk kept; a STOP present on a resumed drive reaching the row; an edited checklist running the setup row a second time; and a `terminal` on the `task` engine refused.
- `test_drive_end.py`: a held push before the checks, a parked check, a held push after the fixes, and a clean end, each with its `consumed`; with `users_checkout` set, the value reaches the step.
- The run driver's own cases pass with no expected value changed.
