### Task 9 — Let `StatisticsFunctions` serve a round's entry and artifact

**Goal:** Make the statistics graph's two functions commit and tick whichever ledger entry and artifact kind their row names, refuse a round's "update" that left the file as `HEAD` holds it, and share the executor builder, while a task run's statistics step behaves exactly as today.

**Depends on:**

- Task 1, whose `user_review_branch_statistics` graph names the same functions as the task graph: `commit_statistics` (outcomes `committed`, `not_committed`, `error`) and `tick_statistics` (`committed`, `landed_wrong`, `error`).
- Task 8, which declares `records/ledger.py` → `REVIEW_STATISTICS_ENTRY` (`"R5s"`) and lets `flip_ledger_entry` take it.

**Where this task stops.** It adds no row runner; Task 10's `run_review_statistics_row` constructs `StatisticsFunctions` with `entry=REVIEW_STATISTICS_ENTRY`, `artifact=STATISTICS_UPDATE_ARTIFACT` and `require_change=True`, and builds its executor with `statistics_executor`. The commit wrapper's `statistics-update` kind already exists: `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`, subject `chore: Update branch statistics for <branch>`, the same one path, and it takes `--flip`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/statistics_run.py`
- `devscene-flow-host/tests/test_statistics_step.py`

**Work:**

- [ ] **The parameters.** `StatisticsFunctions` takes three more keyword-only arguments, none defaulted: `entry: str`, the ledger entry it ticks; `artifact: str`, the commit's artifact kind; and `require_change: bool`. Every use of `STATISTICS_ENTRY` and `STATISTICS_ARTIFACT` inside the class becomes `entry` and `artifact`: the `--flip`, `landed_wrong_reason`, `log_landed`, `report_push` and `tick_entry`. Add `STATISTICS_UPDATE_ARTIFACT: Final = "statistics-update"`. The log lines stay as they are, and so do the observation texts.
- [ ] **`require_change`.** When it is true and `entry` is open, or has no line, in the ledger `HEAD` holds (`records/ledger.py` → `read_committed_ledger_entries`), compare the statistics file with its `HEAD` text (`records/git_tracked.py` → `committed_text`). Identical bytes are `Completed(NOT_COMMITTED_OUTCOME)` before any effect. That outcome is logged `NOT_COMMITTED_LINE` over `UNCHANGED_CAUSE: Final = "the writer returned written and left {path} as HEAD holds it"`, with one `silent-failure` observation, *"The statistics writer reported an update it did not make"*, and the wrapper is not called. With `entry` resolved in `HEAD`, the wrapper is called as today, so a commit that already landed answers exit `3` and is `committed`. An absent file stays `NO_FILE_CAUSE`'s case either way. Update the module docstring's rule to state the three parameters and this check.
- [ ] **The executor and the task row.** In `statistics_run.py`, `_executor` becomes the public `statistics_executor(request, sessions)`, unchanged in body. `run_statistics_row` passes `entry=STATISTICS_ENTRY`, `artifact=STATISTICS_ARTIFACT` and `require_change=False`. Its docstring names both.
- [ ] **`test_statistics_step.py`.**
  - Every existing case constructs the functions with the task row's three values, its expectations unedited.
  - New cases, over planted scripts and a planted repository, with `entry="R5s"` and `artifact="statistics-update"`:
    - a changed file is one wrapper call `--artifact statistics-update --flip R5s --push` and `committed`;
    - a file identical to `HEAD`'s, with `R5s` open in `HEAD`, is `not_committed`, with the exact log line and no wrapper call;
    - the same file with `R5s` `[x]` in `HEAD` calls the wrapper, which answers exit `3`, and is `committed`;
    - `tick_statistics` ticks `R5s` in a `--artifact ledger-flip --entry R5s --push` call.

  Set `PD_BACKOFF_SECS=0`.

**Verification:**

- `tests/test_statistics_step.py` passes, every expected log line and wrapper argument a literal.
- No path through `commit_statistics` returns a `Failed`, whatever `require_change` is.
- `git diff` of `statistics_run.py` shows `run_statistics_row`'s behaviour unchanged: the same graph, functions table, pause phase and narration, and `require_change=False`.

**Deviations from plan:**

- Added `REVIEW_STATISTICS_ENTRY` to `host/entry_ticks.py` → `PUSH_PROBLEMS` (problem text the same as `STATISTICS_ENTRY`'s), a file outside this task's targets: `report_push` indexes `PUSH_PROBLEMS[entry]`, so a `pushed: failed` on an `R5s` commit raised `KeyError` out of `commit_statistics`, against the verification bullet that no path through it fails.
- **Assumption:** the unchanged-file observation's cost text is `the branch statistics stay as HEAD holds them`; the plan names only its problem text. Reversible: one literal in `statistics_step.py` and its test.
- **Assumption:** `require_change`'s `HEAD` reads (`read_committed_ledger_entries`, `committed_text`) raising `RecordError` take the existing `_not_committed` route, so `commit_statistics` still answers only `Completed`. Reversible: one `except` in `_commit`.
- **Assumption:** "identical bytes" compares the file's raw bytes with `committed_text`'s result encoded as UTF-8. Reversible: `_unchanged` in `statistics_step.py`.
