### Task 10 — Give the user-review engine its Run gates row

**Goal:** After the round's UI-test plan update, or after its fixes with `phases.qa` off, have the drive run the round's Run gates and hand off where Task 6 says: at the ledger's next open entry after a pass, at `RG` otherwise.

**Depends on:**

- Task 2: `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`), and `reopen_uncommitted_tick`, which now covers `RG` and which `_drive` already calls before the graph-change gate.
- Task 7: `run_review_gates_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome` in `host/review_gates_run.py`; its `next_entry` is `"RG"` on a hand-off that leaves `RG` open, else `None`.
- Task 8: `unfinished_gate_paths(repo_root, state_dir, branch, number)` in `host/open_review_gates.py`.
- Task 9: the flow's row in `CORE_FOR_FLOW` of `tests/core_agreement.py`, which check 15 needs. Task 9 leaves `tests/test_core_agreement.py` to this task.

**Where this task stops.** The task engine's table, its Run gates row and its cases are unchanged. With `execution.scriptDrivenPlanning` off no drive runs, so nothing here applies.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (docstring only)
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (docstring only)
- `devscene-flow-host/tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_core_agreement.py`, `tests/test_user_review_fix_plan_drive.py`, `tests/test_user_review_fix_plan_interruptions.py`, `tests/test_user_review_fixes_drive.py`, `tests/test_user_review_fixes_interruptions.py`, `tests/test_user_review_ui_test_plan_drive.py`, `tests/test_user_review_ui_test_plan_interruptions.py`, `tests/test_run_driver_command.py`, and the drive helpers they import (`tests/fix_plan_drive_run.py`, `tests/fix_item_drive_run.py`, `tests/ui_test_plan_drive_run.py`)

**Work:**

- [ ] `phases.py`: `REVIEW_RUN_GATES_PHASE`, the flow `user_review_run_gates`, owning `RG`, narrating `[roundgates-drive] ` (letters only, since the watcher's log window colours `[<letters>-drive]`), as the fourth row of the `user_review` table. The docstring's entries with no row become `R4` and `R5`.
- [ ] `engine_run.py`: the row's runner in `_ROW_RUNNERS`, over `_single_row_request`, handed `worked_in_this_drive=request.row_ran`, its `next_entry` passed on; its resolved check `_function_row_resolved` over `RG`, without `call_is_open`, as the task run's `G`: a saved `Interrupt` at a function node keeps it unresolved, so a parked row reaches its runner whatever `RG`'s mark says.
- [ ] `engine_run.py` → `_left_by_an_earlier_drive`: with no fix unfinished, the interrupted paths are `unfinished_update_paths` of the round, else `unfinished_gate_paths` of the round. Update the docstring's steps 3 and 6 and the `user_review` `held` paragraph, `setup_functions.py`'s line on who names such paths, and `run_driver.py`'s list of row prefixes.
- [ ] New cases in `test_engine_run.py` and `test_phases.py`: the row runs after the UI-test plan row; with `phases.qa` off it runs after the fix row; a pass hands off at `R5`; a hand-off at `RG` ends the drive without restarting the table; `RG` ticked with a saved function park still runs the row; a modified round index while `RG` is open does not park the setup row, and the same file with `RG` ticked in `HEAD` does; `row_ran` reaches the row. In `test_core_agreement.py`, the new graph joins `_real_graphs`, the real tables still have no finding, and `test_a_row_with_no_graph_is_found` expects one more finding, at `tables.user_review[3]`: `phase-table: flow 'user_review_run_gates' has no graph to check`; the graph mappings written out in the setup-row cases gain the new graph, and their expected findings stay.
- [ ] Existing suites whose expectations depend on the `user_review` table's rows or its graph digest. That means a suite that drives the table past the UI-test plan row, or that hardcodes the table's flows in a `run_digest` call or a `[run-drive] phase …` log line. The suites listed under `### Targets` are the set. Those that expect `next: RG`: plant `tests/fake_launcher.py` with an `in_session()` step, so the new row hands off at `RG` as before, and add the new graph to each round digest they compute. `tests/test_run_driver_command.py` → `test_a_finished_round_hands_off_done_with_no_end_of_run_check_and_no_closing_label`: add `"user_review_run_gates"` after `"user_review_ui_test_plan"` in the flows its `- graph-hash:` `run_digest` is computed over, and add `"[run-drive] phase user_review_run_gates: resolved"` after the `phase user_review_ui_test_plan: resolved` line. Its ledger already has `RG` `[x]`, so the row resolves without running. Every other expectation stays.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, and so does each other test file listed under `### Targets`, run the same way.
- `grep -n "TASK_ENGINE" devscene-flow-host/src/devscene_flow_host/host/phases.py` shows the task table as before.
- **Deviations from plan:**
  - `tests/test_user_review_ui_test_plan_interruptions.py` → `test_a_job_out_of_time_after_its_fixes_updates_the_plan_first_in_the_next` now expects `(3, "stopped: budget\n", "")`, not `next: RG`. With `HARNESS_JOB_DEADLINE_EPOCH=1` the update row runs first, its first boundary exempt; the round's Run gates row then runs with `worked_in_this_drive=True`, so its boundary is not exempt (`host/review_gates_run.py` → `first_exempt=not worked_in_this_drive`, Task 7), and the drive stops on the budget. The case's agents and landed commits are unchanged. Its docstring bullet says so.
  - `tests/test_engine_run.py` → `test_the_setup_row_is_handed_the_paths_while_fix_planning_is_open[both-resolved]` (renamed `both-resolved-rg-open`) now expects round 1's gate paths, not `()`. Its ledger has `RG` open in `HEAD`, and this task's `_left_by_an_earlier_drive` then names `unfinished_gate_paths`.
  - `tests/test_engine_run.py` → `test_an_updated_round_keeps_…` (`finished` case) now has `phase user_review_run_gates: resolved` in its log. `test_a_fixed_round_starts_its_drive_with_the_update` (`R4` `[-]` case) now runs a faked round Run gates row that hands off at `RG`. Both changes follow from the new row.
  - **Assumption:** `tests/fix_plan_drive_run.py` keeps `scriptsDir` `bin`. It plants `fake_launcher.plant_launcher` with ten `in_session()` steps (`_GATE_DRIVES`), moves the launcher into `bin`, and writes its own config over the one `plant_launcher` writes. This is reversible: it is test-support only, and a case driving more than ten times to `RG` would show up as a launcher refusal.
