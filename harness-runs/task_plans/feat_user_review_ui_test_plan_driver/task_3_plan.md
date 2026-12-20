### Task 3 — Record an unfinished update and undo an uncommitted tick

**Goal:** Let a later drive know that an update was started and has not landed, and exactly which files its writer left, so that it never commits anything else.

**Depends on:** Task 2, which defines `records/ledger.py` → `UI_TEST_PLAN_ENTRY` (`"RU"`).

**Why a record, and not the saved walk.** The graph-change gate discards saved walks. A GitHub job starts from a fresh checkout, and its state bundle never overwrites a plan file git tracks but does add new per-test files. So neither the walk nor "the plan differs from `HEAD`" proves that the files on disk are what the writer left.

**Where this task stops.** It stores, reads and compares. Task 4 writes the record around the writer's run, Task 5 compares and clears it, and Task 9 passes the paths to the working tree check.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_ui_test_update.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_entry.py`
- `devscene-flow-host/tests/test_open_ui_test_update.py` (new), `tests/test_fix_item_entry.py`

**Work:**

- [ ] `UiTestUpdateStore(repo_root, state_dir, branch)`, built as `host/open_fix.py` → `OpenFixStore` is, in its own directory `open_ui_test_update/` under `.flow_walker_state/`, one `<quote(branch, safe="")>.json` per branch. The document is `{"version": 1, "round": <n>, "written": null | {<path>: <state>}}`: `null` while the writer runs, and what it left once it returned. `read` is `None` with no file and a `ValueError` for any other shape. Writes and clears happen under `RefusalStore`'s lock, taken by the caller. The directory name keeps the record in the job's bundle, which carries every `<enc>.json` under that folder.
- [ ] `plan_paths(state_dir, branch)`: the index and the per-test folder, from `records/branch_artifacts.py` → `UI_TEST_INDEX` and `UI_TEST_FILES_TEMPLATE`. `plan_changes(repo_root, state_dir, branch)`: the entries of `records/git_tracked.py` → `uncommitted_changes` at or under those paths, so new, changed and deleted files all count.
- [ ] `unfinished_update_paths(repo_root, state_dir, branch, number)`: `plan_paths` when `RU` is open in `HEAD`'s ledger and the record names round `number` or cannot be decoded; otherwise `()`. With no record, a person's edit of the plan is a person's.
- [ ] `fix_item_entry.py` → `reopen_uncommitted_tick`: do for `RU` what it does for `R3`. A mark resolved on disk and open in `HEAD` goes back to `[ ]`, each entry judged alone, `[-]` in `HEAD` left as it is, every other byte kept. A commit killed after its tick would otherwise have the next launch commit that tick without the plan.
- [ ] The suites: each document shape that is refused, with its message; a record of another round; `RU` resolved in `HEAD` with the record still there; an untracked plan, a deleted test file and a file outside the plan in `plan_changes`; `R3` and `RU` reopened apart and together.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_open_ui_test_update.py` passes, and so does `tests/test_fix_item_entry.py`, run the same way.
- The module's docstring states what cannot be told apart: while an update is unfinished, a person's uncommitted edit of the plan is taken for the update's own and dropped with it.
