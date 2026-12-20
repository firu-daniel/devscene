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
- `devscene-flow-host/tests/test_user_review_fix_plan_drive.py`, `test_user_review_fix_plan_interruptions.py`

**Work:**

- [ ] `phases.py`: `FIX_ITEMS_PHASE = Phase(FIX_ITEMS_FLOW, (FIX_IMPLEMENTATION_ENTRY,), "[fixes-drive] ")`, the second row of the `user_review` table. `engine_run.py`: its runner builds `fix_item_row` for the active round (`active_review_round`, none being a `RecordError`), runs `run_entry_loop` with `fix_items`, then `act_on_loop_exit`. Its resolved check is `fixes_resolved`.
- [ ] `engine_run.py`, before the graph-change gate, since a `continue` there discards the walk: with `R1` and `R2` resolved, ask `unfinished_fix`. Keep the answer for the fix row, and when it is `True` hand the setup row the new `setup_functions.py` constant `WHOLE_TREE`. `check_tree` then leaves out every path. When it is `False`, a modified tracked file parks as today. While `R1` or `R2` is open, the fix-planning paths stay as they are.
- [ ] Answers: on a park, the engine already holds every answered pair it did not consume and its start did not raise. Keep that, so an answer for another phase stays for the engine session. Update the docstrings of these modules, and the row list in `run_driver.py`'s.
- [ ] The existing fix-planning drives now reach the fix row. Make `fake_planning_agent.py`'s default fix plan one that keeps its `## Phase 2 Readiness — Ordered Fix List` heading and has no entry under it. The driver then ticks `R3` in its own commit and hands off at `RG`, because those runs have `qa` off. `test_user_review_setup_drive.py` patches the phase table empty, so it still hands off at `R1` and does not change. In the two fix-planning suites:
  - change `next: R3` to `next: RG`, and update every docstring and test name that says the drive hands off at `R3`;
  - `test_user_review_fix_plan_drive.py` → `_planning_commits` also leaves out `chore: Flow progress R3 for feat_x`. The first-pass test's full subject list gains that subject between the fix plan's commit and the observations commit, and the test asserts that this commit carries the ledger alone;
  - the scripted `# Revised <k>` indexes of `test_a_failed_round_is_committed_before_the_writer_and_the_third_is_converging` get the same empty readiness section, since `read_readiness` refuses an index without the heading.
- [ ] The suites that name the table's rows or its graphs:
  - `test_phases.py`: the `user_review` table has two rows. `test_run_driver_command.py`'s finished round: the digest covers the new graph, the log gains the fix row's `resolved` line, and the case commits its ledger and a plan index with an empty readiness section, since `fixes_resolved` reads both.
  - `test_engine_run.py`, existing cases: `_round_digest` and `_round_request` include the new graph. The three tests that expect `next_entry="R3"` get a fake fix row, which writes the round's plan index with an empty readiness section, ticks `R3` and commits both. They then expect `RU`, which their ledgers leave open, and the fix row's log lines. In the planned-round test, only the fully resolved ledger stays as planted, and that case commits the same index first.
  - `test_engine_run.py`, new cases: with the fix row's runner replaced by a fake, a resolved planning row leads to the fix row, and a ticked `R3` to the next open entry. An unfinished fix does not park on a modified source file, a finished one does, and a gate answered `continue` still treats the fix as unfinished.

**Verification:**

- Each test file listed above passes, run on its own with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- The `task` engine's table and every `task` case are unchanged.
