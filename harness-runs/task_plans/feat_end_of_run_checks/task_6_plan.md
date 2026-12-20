### Task 6 — Run the step at the end of a drive and prove it through whole drives

**Goal:** Make `devscene-run-driver` run the end-of-run step as the last thing a finishing drive does, after its own drive-end commits, and answer `stopped: park` when the step parks.

**Depends on:** Task 5, which provides `host/end_of_run_step.py` → `run_end_of_run_step(EndOfRunRequest(worktree, main_repo, state_dir, branch, environ, narrate)) -> EndOfRunOutcome(kind, consumed)`. `kind` is `"passed"` or `"park"`; on `park` the question is already written. With no check configured it returns `passed` and does nothing.

**The contract the watcher reads, unchanged.** A finished run is exit `0` with `consumed:` and `next: done`. A park is exit `3` with `stopped: park`, then an optional `consumed:` line.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/observed_run.py`
- `devscene-flow-host/tests/test_end_of_run_drive.py` (new)
- `devscene-flow-host/README.md`

**Work:**

- [ ] `run_driver.py` → `_drive`: keep the engine's outcome, let `observations.finish()` and `commit_run_reports` run in the `finally` as they do today, and only then run the step.
  - Run it only when the outcome is `handed_off` with `next_entry` equal to `NEXT_DONE`. Every other outcome, a raised error included, is answered exactly as today.
  - On `passed`, answer the hand-off with the step's `consumed` added to the engine's, without duplicates. On `park`, answer an `EngineOutcome` of kind `park` with the same merged `consumed` and no `held`.
  - Nothing that writes a file on the branch may run after the step.
  - An exception from the step is a fault, exit `2`, through the existing handling.
- [ ] `run_driver.py`: narrate the step under a new prefix, `[checks-drive] `, and state in the module docstring where the step runs, its prefix and that `park` can come from it.
- [ ] `observed_run.py`: let a suite configure checks and plant their scripts.
  - Put `endOfRunChecks` in the main checkout's configuration only, and the scripts under its `bin/`.
  - Teach the fake wrapper the kind `end-of-run-fixes`, with repeated `--path` and the subject `chore: Apply end-of-run fixes for feat_x`, and a `kill-driver-end-of-run` marker that kills the driver at that commit before anything is staged.
  - Leave every existing suite's behaviour as it is.
- [ ] `test_end_of_run_drive.py`: whole drives with a bash check that greps the committable files for `$HOME` and a fix that rewrites it to `~`.
  - A home path in a tracked source file ends rewritten and committed; the check, run again by the test over `HEAD`'s tree, passes; the answer is `next: done`.
  - The same for a home path in the run summary the run-complete row commits, and for one in the run reports record. Plant the second so that the drive-end commit is what lands it. The fix is the newest commit in both.
  - With no finding, the subjects are the same as in a drive with no check configured.
  - A check that still fails, and one whose script is missing, each answer exit `3` with `stopped: park` and one question naming the check. After an answer and a repaired tree or script, the next drive runs the check again and ends `next: done`, its `consumed:` line naming the pair.
  - A driver killed at the fix's commit, then driven again, ends with exactly one `chore: Apply end-of-run fixes for feat_x` commit.
  - A check, a fix and a check list changed in the working copy, and committed there, change nothing about what runs.
  - A drive that hands off at `E` runs no check.
- [ ] `devscene-flow-host/README.md`: describe the step in **The run driver.**, including when it runs and that it is not a table row. Add the `end_of_run_checks/` record to what the package keeps, the `[checks-drive] ` prefix to the `--log` row, and the step's park to the exit table.

**Verification:**

- `test_end_of_run_drive.py` passes: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_end_of_run_drive.py`.
- With no check asked for, `observed_run.py` plants the same configuration and scripts as before this task.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` are clean.

**Deviations from plan:**

- `observed_run.py` gains two things the Work does not name. With checks configured, the run copy commits a `.gitignore` for its walk state and clarifications, as an adopting repository has; without it the step would count its own record and question as files to commit. A `summary-names-home` marker makes the fake `run-summary.sh` write a home path.
- The README's `host` row also names the public names of the four `end_of_run_*` host modules, which Tasks 4 and 5 left out.
- That the existing suites over `observed_run.py` behave as before rests on reading the diff: with no `checks`, the planted configuration, scripts and commits are the same, and the fake wrapper only gains branches for the new kind. Running those suites is deferred to the Run gates phase.
