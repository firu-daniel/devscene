### Task 9 — Give the user-review engine its UI-test plan row

**Goal:** After the round's last fix, have the drive run the UI-test plan update and hand off at the next open entry, `RG` in a headless round.

**Depends on:**

- Task 2: `UI_TEST_PLAN_ENTRY` (`"RU"`).
- Task 3: `unfinished_update_paths(repo_root, state_dir, branch, number)`, the plan's paths while an update is unfinished and `()` otherwise; and `reopen_uncommitted_tick`, which now covers `RU` and is already called before the graph-change gate.
- Task 7: `run_ui_test_plan_row(request, *, worked_in_this_drive)` in `host/ui_test_plan_run.py`.
- Task 8: the flow's row in `CORE_FOR_FLOW`, which the phase-table check needs, and the graph in `_real_graphs` of `tests/test_core_agreement.py`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` (docstring only)
- `devscene-flow-host/tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_run_driver_command.py`, `tests/fix_item_drive_run.py`, `tests/test_user_review_setup_drive.py`, `tests/test_core_agreement.py`

**Work:**

- [ ] `phases.py`: `UI_TEST_PLAN_PHASE`, the flow `user_review_ui_test_plan`, owning `RU`, narrating `[uitests-drive] ` (letters only, since the watcher's log window colours `[<letters>-drive]`), as the third row of the `user_review` table. The docstring's list of entries with no row now starts at `R4`.
- [ ] `engine_run.py`: the row's runner in `_ROW_RUNNERS`, and its resolved check, `_function_row_resolved` over `RU` with `call_is_open=True`. `RU` seeded `[-]` is resolved, so `phases.qa` off starts no writer.
- [ ] `engine_run.py`: an `EngineRequest` field `row_ran`, default `False`, set once any phase row has run in this drive, handed to the row as `worked_in_this_drive`. `fixes_planned` and what the fix row is told stay as they are.
- [ ] `engine_run.py` → `_left_by_an_earlier_drive`: with the fix plan resolved and no fix unfinished, the interrupted paths are `unfinished_update_paths`' for the active round. The working tree check then leaves out those paths and nothing else. Update the module docstring's steps 3 and 6, and `setup_functions.py`'s line on who names such paths.
- [ ] The suites. New cases: the row runs after the fix row and its hand-off is the next open entry; `RU` `[-]` runs nothing; `RU` ticked with a walk saved at `commit_update` runs the row; a plan file left by an unfinished update does not park, and the same file without the record does, as does a source file in both cases; `row_ran` is false on a drive whose earlier rows were all resolved; a park holds the round's answered pairs. Existing cases: the round's digest and narrated lines gain the new flow, found with `grep -rn "user_review_fixes" devscene-flow-host/tests`, and an open `RU` is no longer a hand-off. In `test_core_agreement.py`, `test_a_row_with_no_graph_is_found` expects one more finding after `tables.user_review[1]`, at `tables.user_review[2]`: `phase-table: flow 'user_review_ui_test_plan' has no graph to check`. The graph mappings written out in `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` gain the new graph, and their expected findings stay as they are.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, and so do `tests/test_phases.py`, `tests/test_run_driver_command.py`, `tests/test_user_review_setup_drive.py` and `tests/test_core_agreement.py`, each run the same way.
- The `task` engine's table and its cases are unchanged.

**Deviations from plan:**

- `tests/test_user_review_setup_drive.py` needed no edit: it patches the round's phase table empty, and its digest covers the setup graph alone. Its run is deferred to the Run gates phase, since this unit did not edit it.
- `commands/run_driver.py`'s module docstring, not a listed target, names the new row's `[uitests-drive] ` prefix, because it lists every row's prefix.
- The suites that import the edited `tests/fix_item_drive_run.py` (`tests/test_user_review_fixes_drive.py`, `tests/test_user_review_fixes_interruptions.py`) were not run, since this unit did not edit them. That the new digest fits them rests on reading; their run is deferred to the Run gates phase.
