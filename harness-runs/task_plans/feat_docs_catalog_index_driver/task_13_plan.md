### Task 13 — Show a docs run's end-of-run checks through whole drives

**Goal:** Whole drives show that a docs catalog run the driver finishes ends with the configured end-of-run checks, over the tree it ends with, and that after an answer or an interruption the next launch runs them again and starts no docs agent.

**Depends on:** Task 12, the last task before this one that relies on `docs_catalog_drive_run.py` as it stands, and Task 9, which made a finished docs drive run the end-of-run step and keep committed boxes while a fix is owed a commit.

**The behaviour under test.** The check list and scripts are the main checkout's. A failing check gets its fix and runs again; the fixes are one pushed commit, `chore: Apply end-of-run fixes for feat_x`, artifact kind `end-of-run-fixes`. A check that still fails parks: `(3, "stopped: park\n", "")` and one question. The step's lines open with `[checks-drive] `. The prompt-injection screen runs at every launch and is no docs agent.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_end_of_run_drive.py` (new)

**Work:**

- [ ] `docs_catalog_drive_run.py`: take an optional `observed_run.py` → `PlantedCheck`, planted in the main checkout's configuration and scripts, and commit the `end-of-run-fixes` kind in the wrapper, each `--path` alone, under the fixed subject, with a way to end the driver before that commit. A run with no check still refuses that kind. State both in the module docstring.
- [ ] After the index: a word the check refuses, planted in a source file and one written into the index by its stubbed writer, are both rewritten, in one commit that is the run's last, and the answer is `next: done`. A checklist with no open entry runs the check and finishes with no docs agent. With no check configured, such a run is `next: done` with no `[checks-drive] ` line and no commit. While an entry is left open, no check runs.
- [ ] The park: a fix that does not help parks. A launch with no answer runs no check and stays parked. After an answer with the correction made, the next launch runs the check, finishes, and starts no docs agent; with nothing corrected it parks again.
- [ ] Interruptions, each in the same copy and, where the tree allows it, in a fresh clone: a driver killed after the fix and before its commit; and a launch that finds STOP before the checks have passed. The next launch parks on nothing, starts no docs agent, and leaves exactly one fix commit that holds the fix's change.
- [ ] The checklist itself changed by a killed fix, once in an entry's text and once in a box line's path, the new path naming a document already committed, since the support module fails a commit that ticks a path with no document: the next launch keeps every box ticked, starts no docs agent, commits the change, and finishes. Also a changed documents graph between the park and the answered launch: no other question. No case leaves a ledger or an observations file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_catalog_end_of_run_drive.py` passes.
- In each finished case the check passes over a clean checkout of `HEAD`, as `tests/test_user_review_end_of_run_drive.py` → `_assert_head_passes` shows it for a round.
- The box-line case fails when `host/engine_run.py` calls `reopen_uncommitted_ticks` without asking `unfinished_docs_end_of_run`: read the case against that code and confirm it reaches it.
- The new module opens with the rule it enforces and lists what it leaves out: the step's own cases, which `tests/test_end_of_run_step.py` holds.
