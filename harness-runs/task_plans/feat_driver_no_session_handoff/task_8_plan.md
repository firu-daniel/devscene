### Task 8 — Carry whole drives past an open interactive-test entry

**Goal:** Whole drives show that a run with `E` or `R4` open goes on to the next entry and finishes, and the suites that used that entry as a place to stop use another one.

**Depends on:** Task 7. Its contract: on every launch the setup row's `write_ledger` marks an open `E` (task engine) or `R4` (user-review engine) `[-]` and adds `qa` to the ledger's `- remote-skipped:` line, and `commit_ledger` commits it as `chore: Add flow-progress ledger for <branch>`. So a drive that runs the real setup row never answers `next: E` or `next: R4`; it goes on to `G` or `RG`.

**How to stop a drive instead.** Where a case checks work done before `E`, plant the ledger entries after `E` as `[x]`, so the drive answers `next: done`; its end-of-run step then runs with no check configured and passes. Where the ledger is created by the drive itself, use `fake_launcher.py`: a passing launch when the case can go on, or `refuse(<reason>)`, which parks the run at the Run gates row.

### Targets

- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_run_driver_control.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`
- `devscene-flow-host/tests/test_end_of_run_drive.py`
- `devscene-flow-host/tests/test_observations_drive.py`
- `devscene-flow-host/tests/test_observations_kill.py`
- `devscene-flow-host/tests/test_run_reports_command.py`
- `devscene-flow-host/tests/test_run_reports_drive.py`
- `devscene-flow-host/tests/test_run_reports_row_commit.py`
- `devscene-flow-host/tests/test_user_review_end_of_run_drive.py`

**Work:**

- [ ] In the first nine suites, replace each expected `next: E` with the stop the rule above gives, and update the log lines that follow from it. Keep every assertion about the rows, commits, reports and observations the case is for.
- [ ] `test_end_of_run_drive.py`: turn the case that checked no end-of-run check runs at a hand-off at `E` into one that plants `E` open with every later entry resolved: the drive marks it skipped, applies the configured check, and answers `next: done`.
- [ ] `test_run_driver_control.py`: add a task run with `E` open and `- remote-skipped: none`: one commit skips the entry, the agent record holds no `qa-tester` session, no dev-server script is called, and the run goes on to `G`.
- [ ] `test_user_review_end_of_run_drive.py`: add the same for a round with `R4` open, through to `next: done` with its configured check applied.

**Verification:**

- The ten suites pass, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`; in the last one, a case that still ends at `R5d` is Task 11's.
- `git grep -nE 'next: (E|R4)\b' -- devscene-flow-host/tests/test_run_*.py devscene-flow-host/tests/test_observations_*.py devscene-flow-host/tests/test_end_of_run_drive.py` prints nothing.

**Deviations from plan:**

- `tests/observed_run.py`, which is not under `### Targets`, changed too: six of the target suites, and the new case of `test_run_driver_control.py`, take their planted ledger from it. It gained `closed`, which plants `Ds` and `Do` `[x]`, and `plant_gates`.
- The planted ledgers of `test_run_driver_command.py`, `test_run_driver_control.py` and `test_run_driver_walk.py`, and the `closed` cases, carry `E` as `[-]`, not open. Only the new skip cases and the end-of-run case plant `E` or `R4` open.
- The planning-staleness case of `test_observations_drive.py` reopens `Ds` and `Do` between its two drives, where it used to tick `E`.
- `tests/test_user_review_end_of_run_drive.py` does not pass whole. `test_a_drive_that_hands_off_at_r5d_runs_no_check`, which this task left unchanged and which is Task 11's, exits `2`: `run-driver: the graph names function 'settle_docs_phase_off', which the function host does not provide`. Task 1 put that function in the graphs and Task 9 adds it to the host.
- The `git grep` check above proves nothing on macOS: that `git grep -E` does not support `\b`, and it printed nothing before the edits as well. The check was made instead with `grep -rnE "next: (E|R4)([^A-Za-z0-9]|$)" devscene-flow-host/tests --include=*.py`, which listed the old stops before the edits and prints nothing after them.
- "No dev-server script is called" is shown by a recording `start-dev-server.sh` in both checkouts. The plugin's own dev-server scripts are not recorded; the claim for them rests on no agent session having run.
- `tests/test_clarification_digest_drive.py`, which this task did not edit, was run once because it shares `observed_run.py`; it passed. The test-run rule leaves that run to the Run gates phase.
