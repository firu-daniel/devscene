### Task 14 — Give the user-review engine its fix row

**Goal:** Make the run driver run the fixes after fix planning, and hand the round off at its next open step.

**Depends on:**

- Task 9: `FIX_ITEMS_FLOW` and `fix_item_row(number)`.
- Task 10: `unfinished_fix(walker, repo_root, state_dir, branch, row)` and `fixes_resolved(…)`, with the same arguments.
- Task 11: `LoopRequest(fix_items=FixItems(unfinished=…))`.
- Task 12: `act_on_loop_exit`, which parks a stopped fix.
- Task 13: the flow's row in `CORE_FOR_FLOW`, without which the phase-table check fails.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`, `host/engine_run.py`, `host/setup_functions.py`, `commands/run_driver.py`
- `devscene-flow-host/tests/fake_planning_agent.py`, `fix_plan_drive_run.py`
- `devscene-flow-host/tests/test_phases.py`, `test_engine_run.py`, `test_setup_functions.py`, `test_run_driver_command.py`
- `devscene-flow-host/tests/test_user_review_fix_plan_drive.py`, `test_user_review_fix_plan_interruptions.py`, `test_user_review_setup_drive.py`

**Work:**

- [ ] `phases.py`: `FIX_ITEMS_PHASE = Phase(FIX_ITEMS_FLOW, (FIX_IMPLEMENTATION_ENTRY,), "[fixes-drive] ")`, the second row of the `user_review` table. `engine_run.py`: its runner builds `fix_item_row` for the active round (`active_review_round`, none being a `RecordError`), runs `run_entry_loop` with `fix_items`, then `act_on_loop_exit`. Its resolved check is `fixes_resolved`.
- [ ] `engine_run.py`, before the graph-change gate, since a `continue` there discards the walk: with `R1` and `R2` resolved, ask `unfinished_fix`. Keep the answer for the fix row, and when it is `True` hand the setup row the new `setup_functions.py` constant `WHOLE_TREE`. `check_tree` then leaves out every path. When it is `False`, a modified tracked file parks as today. While `R1` or `R2` is open, the fix-planning paths stay as they are.
- [ ] Answers: on a park, the engine already holds every answered pair it did not consume and its start did not raise. Keep that, so an answer for another phase stays for the engine session. Update the docstrings of these modules, and the row list in `run_driver.py`'s.
- [ ] The existing fix-planning and setup drives now reach the fix row. Make `fake_planning_agent.py`'s default fix plan one with no readiness entry. The driver then ticks `R3` and hands off at `RG`, because those runs have `qa` off. Change `next: R3` to `next: RG` in those suites, and leave their commit assertions as they are.
- [ ] `test_engine_run.py`: with the fix row's runner replaced by a fake, a resolved planning row leads to the fix row, and a ticked `R3` to the next open entry. An unfinished fix does not park on a modified source file, a finished one does, and a gate answered `continue` still treats the fix as unfinished.

**Verification:**

- Each test file listed above passes, run on its own with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- The `task` engine's table and every `task` case are unchanged.
