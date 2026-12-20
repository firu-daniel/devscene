### Task 8 — Update this repository's own script copies and the driver's documents

**Goal:** Carry the changed shipped scripts into this repository's own `scripts/`, and bring the two documents that describe the driver's launch and its end up to date.

**Depends on:** Tasks 1, 2 and 6. What they changed:

- Task 1 added the artifact kind `end-of-run-fixes` to `commit-on-branch.sh` and `lib/unit-commit-lib.sh`. It takes one or more `--path` values anywhere in the tree, and its subject is `chore: Apply end-of-run fixes for <branch>`.
- Task 2 added `hr_end_of_run_checks_configured` to `lib/harness-run-lib.sh`. `planning_driver_ready` in `autonomous-watcher.sh` now also launches the driver over a finished ledger when the main checkout's `endOfRunChecks` is not empty. The off reason's text did not change. With a check configured, `classify_run_exit` records a driver stop other than `stopped: park` over a finished ledger as `paused` with `pause_reason` `unfinished`, not `completed`, and the next resume launches the driver again.
- Task 6 made the driver run the configured checks after the run-complete row and its own drive-end commits, only when it is about to hand off `done`. It narrates them under `[checks-drive] `, and answers `stopped: park` when a check cannot be made to pass, cannot be run, or its fix cannot be committed.

### Targets

- `scripts/autonomous-watcher.sh`
- `scripts/commit-on-branch.sh`
- `scripts/lib/harness-run-lib.sh`
- `scripts/lib/unit-commit-lib.sh`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] Copy each of the four scripts from its template under `cli/templates/scripts/`, byte for byte, keeping each target's file mode. Change nothing else in them.
- [ ] `docs/watcher.md`, the launch: in **When a launch takes it.** and the off-reason paragraph, add that a finished ledger still takes the driver when the main checkout configures an end-of-run check, and why: the ledger cannot show that the checks are owed. In **The sequence**, say that the driver applies the checks after the run-complete step, before `next: done`, and that it can park there.
- [ ] `docs/watcher.md`, the classification: in §1 step 7, the `completed` and `paused` rows of the state table, and the driver's exit `3` row, add that with an end-of-run check configured, a driver stop such as `stopped: stop` or `stopped: kill-switch` over a finished ledger is `paused` / `unfinished`, because the checks are still owed.
- [ ] `docs/watcher.md`, the `commit-on-branch.sh` row: add `end-of-run-fixes` to the kinds that take `--path`, correcting the count in that sentence.
- [ ] `docs/flow-graph-walker.md`: add a dated decision record after the last Phase D record, in the form the others use, with the reason for each decision. Leave the earlier dated records as they are. The decisions:
  - the step is not a table row, because the driver commits two records after the last row;
  - the check list and scripts come from the main checkout, because they run outside the sandbox;
  - the tree is recorded before the first fix, because a passing check does not show that a fix was committed;
  - a finished ledger relaunches the driver when checks are configured;
  - a finding is fixed or parks, and no answer can skip it.

  End it with the **Not yet run.** statement the other records carry, naming the suites that hold the behaviour: `devscene-flow-host/tests/test_end_of_run_drive.py`, `test_end_of_run_step.py`, `test_end_of_run_scripts.py` and `test_end_of_run_record.py`, and `cli/test/watcher-planning-driver.test.mjs`.

**Verification:**

- `git diff --no-index` between each template and its copy under `scripts/` shows no content difference, and `git diff --summary` shows no mode change.
- `bash -n` accepts each of the four scripts.
- The story index's `## Scope register` derivation entries B, C and E, run again, reach no site that the register does not list.

**Deviations from plan:**

- The run's permissions refused `cp`, so each template's changes were applied to its copy with the edit tool. `git diff --no-index --stat` between each template and its copy then reported 0 insertions and 0 deletions, and `git diff --summary` reported no mode change.
- Evidence downgrade: `bash -n` on each of the four scripts was refused by the run's permissions. The claim that they parse rests on `scripts/typecheck.sh`, whose `check-shell-parse` step answered `133 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`.
- `docs/watcher.md` also says that an end-of-run checks park can be the source of `stopped: park` and that the pairs which answered one are among those the driver names as consumed, because both lists would otherwise leave the new park out.
