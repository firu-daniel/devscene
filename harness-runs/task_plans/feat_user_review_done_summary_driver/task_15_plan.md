### Task 15 — Drive a round's end-of-run checks end to end

**Goal:** Show through whole `devscene-run-driver --engine user_review` drives that a round the driver finishes ends with every configured check passing over its committed tree, parks when a check cannot be made to pass, and commits an interrupted fix once without parking on it.

**Depends on:**

- Task 13: `ReviewCompleteRun` and `complete_drive` in `tests/review_complete_drive_run.py`, whose drive lands the round's section with `R5` ticked and answers `next: done`. Its commit wrapper makes an `--artifact end-of-run-fixes --path <p>… --push` call as `chore: Apply end-of-run fixes for feat_x`, and `killed_drive("end-of-run-fixes")` ends the driver with `SIGKILL` at that commit, before anything is staged.
- Task 12: the step runs after a round's `done`, narrated under `[checks-drive] `; while `HEAD` has `R5` resolved and the end-of-run record exists, the working tree check parks on nothing.

**The planted check.** `endOfRunChecks` is configured in the main checkout alone, over two scripts under its `bin/`. The check greps the committable files (`git ls-files -z --cached --others --exclude-standard`) for the word `UNFIXED` and fails when one holds it; the fix rewrites it to `FIXED`. Neither script, which sits outside the run copy, is searched. `tests/test_end_of_run_drive.py` shows the same for a task run.

**Where this task stops.** The step's rounds, its other parks and workflow files are `tests/test_end_of_run_step.py`'s; the watcher's reading of the answer is the `cli` suite's.

### Targets

- `devscene-flow-host/tests/review_complete_drive_run.py`
- `devscene-flow-host/tests/test_user_review_end_of_run_drive.py` (new)

**Work:**

- [ ] **The harness.** `ReviewCompleteRun` gains the keyword `checks`, name, check body and fix body each, a `None` body planting no script. A marker makes the fake `run-summary.sh` put `UNFIXED` in the section it writes.
- [ ] **What the checks cover.** `UNFIXED` in a source file, in the round's section, and in the run reports record the drive commits as it ends, each end rewritten: the newest commit is the fix's, holds that file alone, and the check passes over a fresh clone of the branch. With nothing to fix, the commits are those of a drive with no check configured. With no check configured, no `[checks-drive] ` line is logged. With `R5d` open the drive hands off at `R5d` and runs no check.
- [ ] **Parks.** A check whose fix changes nothing answers `stopped: park`, with one question raised by `end-of-run-checks`, every ledger entry resolved in `HEAD`. Answered with the file corrected and committed, the checks run again and the answer is `consumed: 1`, `next: done`. Answered with the correction left uncommitted in the run copy, the launch does not park on it, and it is committed in the one `end-of-run-fixes` commit. Answered with nothing corrected, it parks again. A missing check script parks naming it, and once restored in the main checkout the round finishes.
- [ ] **Interruptions.** A drive killed at the fix's commit leaves the fix on disk and `HEAD` unfixed; the next drive writes no question and makes exactly one fix commit, in the same copy and in a fresh checkout, where the fix is made again. A park answered and then stopped by STOP answers `stopped: stop`; with the pair archived as the watcher does, the next drive runs the checks and finishes.
- [ ] **Outside the window.** With `R5` resolved and no record, a modified tracked file parks the launch on the working tree question and no check runs.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_end_of_run_drive.py` passes. Its header opens *"The rule this file exists to enforce"*.
- `bash scripts/python-service.sh --package devscene-flow-host typecheck` passes over the changed harness.
- Every expected value is a literal, a short sha excepted.
