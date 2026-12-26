### Task 8 — Drive a typed task run to its end from the command

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on from the documentation phase through the closing steps and the end-of-run checks, record the run's observations, and end in `action: done` with the run's summary.

**Depends on:**

- Task 1: `ObservationsTarget.users_checkout`, `start`, `resume`, `suspend`, `finish`, `release`, `abandon_sessions`.
- Task 2: `TerminalDrive.note_started(observations, numbered)`.
- Tasks 5 and 6: the four closing rows run with a `TerminalDrive`.
- Task 7: `end_drive(…, own_changes=…)`, filled from Task 4's `runs_closing_changes`.
- Task 4: `TASK_RUN_HEADING` in `records/run_reports.py`.

**Where this task stops.** The older suites whose runs now go on past `Dd` are Task 10's. The planted run for the end-to-end suites is Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` (the log directory's name)
- `devscene-flow-host/tests/test_terminal_task_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] **The table.** Both engines drive their whole `PHASE_TABLES` row, so `_TABLES` goes. The one hand-over left is at an open `E`.
- [ ] **The observations**, on `task` only. The record is the one a headless run of the branch uses: `planning_directory(<main checkout>/<its stateDir>/autonomous_logs/<branch>.log)` / `RECORD_FILENAME`, which is where `autonomous-watcher.sh` puts the log and which it removes when it cuts the branch anew. `run` starts a drive, `returned` resumes it, and agents handed out are noted under their heartbeat numbers. Every end of a call, a fault included, is `finish` when `HEAD`'s ledger has `Do` resolved, and `suspend` otherwise. `engine_run.py` calls `abandon_sessions` where an edited prompt drops the step.
- [ ] **The end**, on `task`, once no ledger entry is open: `finish`, then `commit_run_reports`, then `end_drive` with `users_checkout` and `own_changes`, in the headless order. The step's consumed pairs go to `note_consumed`, so its answered question is archived. An end at `E` runs none of this.
- [ ] **What is printed.** `done` on `task` has `next: E`, or `summary:` when `HEAD` holds the `## Task run` section, or neither. A `run` that found every entry resolved before any row ran also prints one `note:` that the run was already finished. A summary not written or not committed shows in the row's own notes.
- [ ] Both module docstrings: the whole-table drive, the four rows, the observations, and that a hand-set tick at `Ds` to `D` counts as that step being done.

**Verification:**

- `test_terminal_task_run.py`, as literal lines: the statistics writer handed out by the call that ends the documentation phase, and by the one that sees the gates pass with the phase off; the notes of each later step and `done` with `summary:`; a failure of each best-effort step as a note, with the run going on; `done` with no `summary:` after a refused summary commit.
- Each question there with its `then:`: a failed completion check, a refused tick, a held push, a user's change, and an end-of-run check that cannot be run, still fails, or whose fix was not committed. An answer goes on in the same session.
- STOP, the kill switch, PAUSE and three overloaded returns while the writer is out, each naming its file and the command.
- A finished run typed again: no commit, no agent, the `note:` and `summary:`.
- `test_engine_run.py`: a fresh and a resumed drive at `Ds`, an edited prompt before the writer and after the last row, and every headless case unchanged. No output names an agent the call did not hand out.
