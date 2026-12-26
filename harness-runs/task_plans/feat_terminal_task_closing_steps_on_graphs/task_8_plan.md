### Task 8 — Drive a typed task run to its end from the command

**Goal:** `devscene-flow-walker run --engine task` and `returned --engine task` go on from the documentation phase through the closing steps and the end-of-run checks, record the run's observations, and end in `action: done` with the run's summary.

**Depends on:**

- Task 1: `ObservationsTarget.users_checkout`, `start`, `resume`, `suspend`, `finish`, `release`, `abandon_sessions`.
- Task 2: `TerminalDrive.note_started(observations)`, which puts the pending agents in the session table under the drive's own session numbers. The dispatch number of a heartbeat is not passed: it repeats within a drive.
- Tasks 5 and 6: the four closing rows run with a `TerminalDrive`.
- Task 7: `end_drive(…, own_changes=…)`, a callable of no arguments over Task 4's `runs_closing_changes(repo_root, state_dir, branch, *, main_repo, home, observations, graphs)`, with the call's main checkout and its `environ.get("HOME")`. Its answer includes the run reports record while its bytes are the run's own.
- Task 4: `TASK_RUN_HEADING` in `records/run_reports.py`.

**Where this task stops.** The older suites whose runs now go on past `Dd` are Task 10's. The planted run for the end-to-end suites is Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/terminal_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_observations.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py` (the log directory's name)
- `devscene-flow-host/tests/test_terminal_observations.py` (new)
- `devscene-flow-host/tests/test_terminal_task_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] **The table.** Both engines drive their whole `PHASE_TABLES` row, so `_TABLES` goes. The one hand-over left is at an open `E`.
- [ ] **The observations**, on `task` only. The record is the one a headless run of the branch uses: `planning_directory(<main checkout>/<its stateDir>/autonomous_logs/<branch>.log)` / `RECORD_FILENAME`, which is where `autonomous-watcher.sh` puts the log and which it removes when it cuts the branch anew. `run` starts a drive and `returned` resumes it. `engine_run.py` calls `abandon_sessions` where an edited prompt drops the step. How a call ends is decided in `host/terminal_observations.py` → `end_call(observations, *, repo_root, state_dir, branch)`: it reads `Do` with `records/ledger.py` → `read_committed_ledger_entries`, awaits `finish()` when `HEAD` holds it resolved, and calls `suspend()` otherwise, also when `HEAD` has no ledger or it cannot be read. It raises no error of its own. The command reads no ledger: it awaits `end_call` once after `run_engine`, whether that returned, raised `AgentsNeeded` or `WaitNeeded`, or failed, and a fault then goes on unchanged. After `AgentsNeeded` it calls `note_started` first.
- [ ] **The end**, on `task`, in the headless order. After `end_call`, `commit_run_reports` runs at every end `run_engine` returned from, as today: a hand-off at `E`, a park and a stop included, and agents needed, a wait and a fault not. Then, only for a hand-off with no `next_entry`, `end_drive` runs with `users_checkout` and `own_changes`, and the step's consumed pairs go to `note_consumed`, so its answered question is archived. So a hand-off at `E` holds the observations and commits the run reports, and runs no end-of-run check.
- [ ] **What is printed.** `done` on `task` has `next: E`, or `summary:` when `HEAD` holds the `## Task run` section, or neither. A `run` whose outcome has `already_finished` also prints one `note:` that the run was already finished. `run_engine` sets that new `EngineOutcome` field, `False` by default, in a typed task drive that hands off with no open entry and ran no table row in the whole call, one that ran before an edited prompt took the table again included. The command only renders it. A summary not written or not committed shows in the row's own notes.
- [ ] The docstrings of the three modules: the whole-table drive, the four rows, the observations, and that a hand-set tick at `Ds` to `D` counts as that step being done.

**Verification:**

- `test_terminal_observations.py`, over a planted repository: with `Do` open at `HEAD`, with `Do` resolved on disk only, and with no ledger or an unreadable one, `end_call` leaves the observations uncommitted and in the record; with `Do` resolved at `HEAD` it commits them; the same two answers when it is awaited while a fault is on its way out, and the fault is the error that arrives.
- `test_terminal_task_run.py`: a call that fails in a row keeps its entries for the next call and prints the row's fault.
- `test_terminal_task_run.py`, as literal lines: the statistics writer handed out by the call that ends the documentation phase, and by the one that sees the gates pass with the phase off; the notes of each later step and `done` with `summary:`; a failure of each best-effort step as a note, with the run going on; `done` with no `summary:` after a refused summary commit.
- Each question there with its `then:`: a failed completion check, a refused tick, a held push, a user's change, and an end-of-run check that cannot be run, still fails, or whose fix was not committed. An answer goes on in the same session.
- STOP, the kill switch, PAUSE and three overloaded returns while the writer is out, each naming its file and the command.
- A run reports commit refused earlier in the run is made by the call that ends in `next: E`, which runs no end-of-run check and leaves the observations in the record. `test_a_stop_names_its_file_and_commits_the_reports_left_uncommitted` holds unchanged.
- A finished run typed again: no commit, no agent, the `note:` and `summary:`.
- `test_engine_run.py`: a fresh and a resumed drive at `Ds`, an edited prompt before the writer and after the last row, `already_finished` true with every entry resolved at the start and false once any row ran, also before an edited prompt, and every headless case unchanged. No output names an agent the call did not hand out.
