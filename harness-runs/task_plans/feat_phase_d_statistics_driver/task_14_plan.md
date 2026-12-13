### Task 14 — Drive Phase D's statistics end to end, with stubbed agents

**Goal:** Show the behaviour the branch promises through the real engine loop: gates pass, statistics land, and the drive hands off at the right entry, whatever the writer does.

**Depends on:** Task 13, which puts `RUN_GATES_PHASE` (owning `G`) and `STATISTICS_PHASE` (owning `Ds`, narrating `[stats-drive] `) next to each other in the task engine's table. A ledger's Phase D entries are, in order, `Dd`, `Ds`, `Do`, `Dc`, `D`.

**Where this task stops.** It adds one suite and changes no source. A fault it finds in an earlier task's code is reported, not worked around in the test.

### Targets

- `devscene-flow-host/tests/test_statistics_drive.py` (new)

**Work:**

- [ ] **The harness.** Drive `run_engine` with the table `(RUN_GATES_PHASE, STATISTICS_PHASE)`, as `tests/test_run_gates_drive.py` → `_engine` does for one row: the two shipped graphs and the real `plugin/`, read only; the planted launcher and process table; `fake_planning_agent.py` for the writer, its file given through `writes`. The stub commit wrapper commits for real in the planted repository: the statistics file with the ledger's `--flip` tick on `--artifact statistics`, the ledger alone on `ledger-flip`, exit `3` with nothing changed, or a planted refusal. It records each call's arguments.
- [ ] **The promised drives:**
  - `phases.docs` `false`, `Dd` `[-]`: one drive passes the gates, dispatches the writer once, and makes one commit that holds `statistics.md` and the ledger with `Ds` `[x]`, from a call carrying `--push`. It hands off `Do`.
  - `phases.docs` `true`, `Dd` open: the drive hands off `Dd`, with no writer session and no statistics file. After `Dd` is ticked, the next drive writes and commits the statistics and hands off `Do`.
- [ ] **The failing writer.** Four cases: the writer returns `not_written`; every attempt's return fails its schema; it returns `written` but writes no file; the statistics commit is refused. In each, the log holds the cause, no commit holds a statistics file, `Ds` is ticked in its own commit, no question file exists, and the drive hands off `Do`.
- [ ] **The resumes:**
  - a drive that dies right after the statistics commit, with the narrator raising on the `D: branch statistics committed:` line, resumes to `Do` with no second writer session and no second statistics commit;
  - a drive started with `Ds` `[x]` and no saved walk runs no row and hands off `Do`;
  - one halted by STOP after the writer returned commits on the next drive, again with no second session.
- [ ] **The header** states the rule and lists what is not covered: a real launcher round, a real model session, and the engine session's own ticks, which are instruction prose.

**Verification:**

- `tests/test_statistics_drive.py` passes, every expected line, commit subject and file list a literal.
- The writer's session count is read from the fake agent's call log in every case, never inferred from the log text.

**Deviations from plan:**

- The harness bullet asks for a planted process table. `EngineRequest` carries no process-table reader, so none can be planted through `run_engine` without a source change, which this task excludes. None is needed: `gate_round.py` reads the table only to end a round, and every round in this suite passes at once. The suite's header says so.
