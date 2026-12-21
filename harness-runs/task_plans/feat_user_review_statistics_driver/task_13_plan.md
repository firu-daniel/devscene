### Task 13 — Add the round's statistics row to the user-review phase table

**Goal:** Make the run driver walk a round's statistics row after the round's Run gates row, hand off at the docs entry while it is open, never repeat a resolved statistics step, and keep a file a stopped drive left modified out of the setup row's tree check.

**Depends on:**

- Task 1, the graph file `user_review_branch_statistics.graph.json`.
- Task 8, `records/ledger.py` → `REVIEW_STATISTICS_ENTRY` (`"R5s"`). A round's closing entries are, in order, `R5d`, `R5s`, `R5o`, `R5c`, `R5`, and `phases.docs` `false` seeds `R5d` `[-]`.
- Task 10, `host/review_statistics_flow.py` → `REVIEW_STATISTICS_FLOW` (`"user_review_branch_statistics"`), a leaf module importing nothing from `devscene_flow_host`; and `host/review_statistics_run.py`: `run_review_statistics_row(RowRequest) -> RowOutcome(kind, consumed, …)`, whose request is built by `engine_run.py` → `_single_row_request`; and `unfinished_statistics_paths(repo_root, state_dir, branch)`, `(statistics path,)` while `HEAD`'s ledger has `RG` resolved and `R5s` open.
- Task 11, which gave the flow its core and function table in `tests/core_agreement.py`.
- Task 12, after which the round drive harnesses read their flows from the tables and plant `R5d` open, so their drives still hand off `next: R5d` once this row exists.

**Where this task stops.** The end-to-end drives are Tasks 14 and 15. The `R5d` hand-off needs no code: step 7 already hands off an open entry no row owns that precedes the row's first entry.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] **The row.** `REVIEW_STATISTICS_PHASE: Final = Phase(REVIEW_STATISTICS_FLOW, (REVIEW_STATISTICS_ENTRY,), "[roundstats-drive] ")`, last in `PHASE_TABLES["user_review"]`, after `REVIEW_RUN_GATES_PHASE`. `host/phases.py` imports `REVIEW_STATISTICS_FLOW` from `host/review_statistics_flow.py` and nothing from `host/review_statistics_run.py`: the runner reaches `host/phases.py` back through `host/single_row.py` → `host/call_failures.py`, so importing it here is the cycle `phases → review_statistics_run → single_row → call_failures → phases`. Only `engine_run.py` imports the runner module. The prefix has no hyphen before `-drive`, because the watcher's log window colours only `[<letters>-drive]`. The docstring's list of ids with no row becomes: the task engine's `E`, and the user-review engine's `R4`, `R5d`, `R5o`, `R5c` and `R5`. `commands/run_driver.py`'s docstring names the new prefix beside `[roundgates-drive] `.
- [ ] **The runner, the resolved check and the left paths**, in `engine_run.py`.
  - `_run_review_statistics_row`, registered in `_ROW_RUNNERS`, returns the outcome's kind and consumed pairs with no `next_entry`. A `handed_off` therefore restarts the table, and the hand-off entry is read from the committed ledger.
  - `_resolved` answers the row with `_function_row_resolved(…, REVIEW_STATISTICS_ENTRY, call_is_open=True)`, as the task statistics row does.
  - `_left_by_an_earlier_drive`: where `unfinished_gate_paths` names nothing, return `unfinished_statistics_paths` of the round, never a fix unfinished.
  - The module docstring's steps 3 and 6 name the row, its entry and those paths.
- [ ] **`test_engine_run.py`**, with the row's runner replaced as the round Run gates cases replace theirs:
  - `RG` `[x]`, `R5d` `[-]`, `R5s` open: the row runs, and a fake that ticks `R5s` leads to a hand-off at `R5o`;
  - `R5d` open: hand-off at `R5d`, the runner never called;
  - `R5d` `[x]`: the row runs;
  - `R5s` `[x]` with a saved walk at `commit`: the row runs; with no saved walk it does not;
  - the runner is handed the request's agent CLI, plugin and session fields;
  - `RG` `[x]` and `R5s` open in `HEAD`: the setup runner is handed `(<state>/branch_statistics/feat_x/statistics.md,)` as its interrupted paths; with `RG` open, the gate paths as before.

  The existing round cases' planted ledgers gain the five closing lines, and their expected hand-off after `RG` follows from those lines.
- [ ] **The suites that pin the table.**
  - `test_phases.py`: the user-review table has five rows and their graph files, `R5s` is owned by the new row while `R0`, `R4`, `R5d`, `R5o`, `R5c` and `R5` have none, the round template tuple carries the new ids, and the header names them.
  - `test_core_agreement.py`: `_real_graphs()` gains the flow; the row-with-no-graph case gains `tables.user_review[4]`'s violation for it; and the two setup cases' graph mappings gain its graph.
- [ ] **`test_run_driver_command.py`.** The finished round gains the five closing lines `[x]`, its digest's flow list gains the flow after `user_review_run_gates`, and its expected log gains `[run-drive] phase user_review_branch_statistics: resolved` after the round Run gates line.

**Verification:**

- Each of the four edited test files passes on its own.
- The task-engine cases in `test_engine_run.py` pass with their expectations unedited.
- `git grep -n "REVIEW_STATISTICS_PHASE" -- devscene-flow-host/src` shows the definition, the table and `engine_run.py`'s two uses.
- `host/phases.py`'s imports, followed transitively, never reach `host/call_failures.py` or `host/single_row.py`: `git grep -n "^from devscene_flow_host" -- devscene-flow-host/src/devscene_flow_host/host/phases.py` names, beside the modules it imported before this task, only `host/review_statistics_flow.py`, and `git grep -n "review_statistics_run" -- devscene-flow-host/src/devscene_flow_host/host/phases.py` prints nothing.
