### Task 14 — Give the user-review engine its fix row

**Goal:** Make the run driver run the fixes after fix planning, and hand the round off at its next open step.

**Depends on:**

- Task 9: `FIX_ITEMS_FLOW` and `fix_item_row(number)`.
- Task 10, all in `host/fix_item_entry.py`: `reopen_uncommitted_tick(repo_root, state_dir, branch) -> bool`, which returns an `R3` mark resolved on disk and open in `HEAD` to `[ ]` and leaves every other ledger line as it is; `unfinished_fix(repo_root, state_dir, branch, row) -> bool`, which reads its own record of the started fix and no walk; and `fixes_resolved(walker, repo_root, state_dir, branch, row) -> bool`.
- Task 11: `LoopRequest(fix_items=FixItems(unfinished=…))`.
- Task 12: `act_on_loop_exit`, which parks a stopped fix.
- Task 13: the flow's row in `CORE_FOR_FLOW`, without which the phase-table check fails. It last changed `tests/test_core_agreement.py`, where `_real_graphs()` already holds the new graph.

`EntryLoopFunctions` ticks `R3` on disk before its commit. The graph-change gate and the setup row both commit the ledger as it is on disk, under their own subjects. So a tick left by a killed driver, or by a refused commit at `close`, must be taken back before either runs. Otherwise `R3` never gets its own `chore: Flow progress R3 for <branch>` commit, which the engine session's Done summary reads the history back to.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`, `host/engine_run.py`, `host/setup_functions.py`, `commands/run_driver.py`
- `devscene-flow-host/tests/fake_planning_agent.py`, `fix_plan_drive_run.py`
- `devscene-flow-host/tests/test_phases.py`, `test_engine_run.py`, `test_setup_functions.py`, `test_run_driver_command.py`, `test_core_agreement.py`
- `devscene-flow-host/tests/test_user_review_fix_plan_drive.py`, `test_user_review_fix_plan_interruptions.py`

**Work:**

- [ ] `phases.py`: `FIX_ITEMS_PHASE = Phase(FIX_ITEMS_FLOW, (FIX_IMPLEMENTATION_ENTRY,), "[fixes-drive] ")`, the second row of the `user_review` table. `engine_run.py`: its runner builds `fix_item_row` for the active round (`active_review_round`, none being a `RecordError`), runs `run_entry_loop` with `fix_items`, then `act_on_loop_exit`. Its resolved check is `fixes_resolved`.
- [ ] `engine_run.py`, on the `user_review` engine when the ledger is the active round's own, before the graph-change gate and so before the setup row: call `reopen_uncommitted_tick`. Then, with `R1` and `R2` resolved, ask `unfinished_fix`. Keep the answer for the fix row, and when it is `True` hand the setup row the new `setup_functions.py` constant `WHOLE_TREE`. `check_tree` then leaves out every path. When it is `False`, a modified tracked file parks as today. While `R1` or `R2` is open, the fix-planning paths stay as they are.
- [ ] Answers: on a park, the engine already holds every answered pair it did not consume and its start did not raise. Keep that, so an answer for another phase stays for the engine session. Update the docstrings of these modules, and the row list in `run_driver.py`'s.
- [ ] The existing fix-planning drives now reach the fix row. Make `fake_planning_agent.py`'s default fix plan one that keeps its `## Phase 2 Readiness — Ordered Fix List` heading and has no entry under it. The driver then ticks `R3` in its own commit and hands off at `RG`, because those runs have `qa` off. `test_user_review_setup_drive.py` patches the phase table empty, so it still hands off at `R1` and does not change. In the two fix-planning suites:
  - change `next: R3` to `next: RG`, and update every docstring and test name that says the drive hands off at `R3`;
  - `test_user_review_fix_plan_drive.py` → `_planning_commits` also leaves out `chore: Flow progress R3 for feat_x`. The first-pass test's full subject list gains that subject between the fix plan's commit and the observations commit, and the test asserts that this commit carries the ledger alone;
  - the scripted `# Revised <k>` indexes of `test_a_failed_round_is_committed_before_the_writer_and_the_third_is_converging` get the same empty readiness section, since `read_readiness` refuses an index without the heading;
  - `fix_plan_drive_run.py` → `FixPlanRun`: a commit to cut at is named by its artifact kind alone, as today, or by its kind and entry, as `ledger-flip R3`, the entry matched against the call's `--entry`. A kind alone cuts at the first commit of that kind; a kind with an entry lets every other entry's commit through. `killed_drive` takes either form, and a new option makes the wrapper refuse the named commit once, with exit 1. Both act before anything is staged. The entry is needed because every drive's setup row calls the wrapper with `ledger-flip --entry R0` first;
  - `test_user_review_fix_plan_interruptions.py` gets one case for each way `R3` is left ticked on disk only: a drive killed at `ledger-flip R3`, and a drive whose `ledger-flip R3` commit is refused, which parks at `close` and is then answered. Before the next drive, both assert that the ledger on disk has `R3` as `[x]` and that `run.marks("HEAD")` has it open. In both, the next drive makes the commit `chore: Flow progress R3 for feat_x`, holding the ledger alone, no earlier commit carries the tick, and the drive hands off at `RG`.
- [ ] The suites that name the table's rows or its graphs:
  - `test_phases.py`: the `user_review` table has two rows. `test_run_driver_command.py`'s finished round: the digest covers the new graph, the log gains the fix row's `resolved` line, and the case commits its ledger and a plan index with an empty readiness section, since `fixes_resolved` reads both.
  - `test_core_agreement.py`, three cases that read the real table: `test_a_row_with_no_graph_is_found` expects, after `tables.user_review[0]`, the violation at `tables.user_review[1]` with the text `phase-table: flow 'user_review_fixes' has no graph to check`. The hand-written graph mappings of `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` gain `user_review_fixes`, and their expected lists stay.
  - `test_engine_run.py`, existing cases: `_round_digest` and `_round_request` include the new graph. The three tests that expect `next_entry="R3"` get a fake fix row, which writes the round's plan index with an empty readiness section, ticks `R3` and commits both. They then expect `RU`, which their ledgers leave open, and the fix row's log lines. In the planned-round test, only the fully resolved ledger stays as planted, and that case commits the same index first.
  - `test_engine_run.py`, new cases: with the fix row's runner replaced by a fake, a resolved planning row leads to the fix row, and a ticked `R3` to the next open entry. An unfinished fix does not park on a modified source file, a finished one does, and a gate answered `continue` still treats the fix as unfinished.

**Verification:**

- Each test file listed above passes, run on its own with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- The `task` engine's table and every `task` case are unchanged.
