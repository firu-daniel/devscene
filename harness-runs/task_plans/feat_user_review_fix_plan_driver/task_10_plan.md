### Task 10 — Give the user-review engine its fix-planning row

**Goal:** Make every driven launch of a round run fix planning after the round's start, then hand off at the first open entry after it, `R3` on a new round.

**Depends on:**

- Task 3's `FIX_PLANNING_ENTRIES`.
- Task 5's `FIX_PLANNING_FLOW` and `interrupted_paths(walker, state_dir, branch) -> tuple[str, ...]`, over a round-bound graph from `bind_review_round(graph, number)`.
- Task 8's `run_fix_planning_row(request: RowRequest) -> RowOutcome`.
- Task 9's `CORE_FOR_FLOW` row, which check 15 needs, and, in `tests/test_core_agreement.py`, its constant `_FIX_PLANNING_GRAPH` and the new graph's entry in `_real_graphs()`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`, `host/engine_run.py`, `host/graph_change.py`, `host/setup_run.py`, `host/setup_functions.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` (its docstring)
- `devscene-flow-host/tests/test_phases.py`, `tests/test_engine_run.py`, `tests/test_graph_change.py`, `tests/test_setup_functions.py`, `tests/test_setup_run.py`, `tests/test_run_driver_command.py`, `tests/test_user_review_setup_drive.py`, `tests/test_core_agreement.py`

**Work:**

- [ ] `phases.py`: add `FIX_PLANNING_PHASE = Phase(FIX_PLANNING_FLOW, FIX_PLANNING_ENTRIES, "[fixplan-drive] ")` as the `user_review` table's one row. The prefix has no hyphen before `-drive`, because the watcher's log window colours only `[<letters>-drive]`. In `engine_run.py`, add its runner to `_ROW_RUNNERS` through `_single_row_request`, and its resolved check: `_function_row_resolved` over `R2` with `call_is_open=True`. Correct both docstrings, and `run_driver.py`'s, where they say the engine's table is empty or that a round's start is all the driver does.
- [ ] A new round must not walk an older round's saved walk. Make `graph_change.py` → `_discard_walk` public, and on the `user_review` engine, when the ledger is not the active round's, discard the table rows' walks before the setup row runs. Never discard the setup row's own walk, whose open park still holds the run. A drive killed before the new ledger is written discards them again.
- [ ] The setup row's `check_tree` runs on every launch, and a drive that was killed, stopped, parked on a refused commit or parked on a writer's failure leaves its own tracked files modified. Pass `interrupted_paths`, read before the setup row when the ledger is the active round's and `R1` or `R2` is open, through `SetupRequest` to `SetupFunctions`, and leave out of `modified` every path equal to one or under one of them. Any other modified file parks as today.
- [ ] `_held` already keeps every answer the driver's start did not raise and the drive did not consume. Keep that rule, and correct its docstring: those answers are now the fix plan's unused ones and the engine session's.
- [ ] Tests: correct the table, digest and hand-off expectations this changes. `test_user_review_setup_drive.py` is about the round's start alone, so run its drives over an empty table for that engine, patched where `run_driver` reads it, and say so in its docstring. In `test_core_agreement.py`, three cases check the real tables over hand-written graphs: `test_a_row_with_no_graph_is_found` gains `Violation("tables.user_review[0]", "phase-table: flow 'user_review_fix_planning' has no graph to check")` between its last `tables.task` violation and `setup.task[0]`, and `test_a_setup_row_whose_flow_has_no_core_is_found` and `test_a_setup_graph_routing_a_ledger_is_found` gain the new graph in their mappings and expect what they do today. Add cases for the bullets above, and one that a round with `R1` and `R2` resolved goes straight to its first open entry with no agent started.

**Verification:**

- Each test file above passes, run on its own with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`. `test_phases.py` asserts the new row's flow, entries and narration prefix as literals.
- A modified plan file, or a modified `<state_dir>/lessons.md`, left by an interrupted drive does not park, with the saved walk present, missing or unreadable. Nor does one left by a writer that failed or returned a `blocker`: the launch after the answer goes on to the writer. The same file modified while the round waits on the writer's questions, or at the limit, does park, and the edit is still on disk; a modified source file always does.
- An answered Phase A pair is in `held` on a park and is never in `consumed`.
- Every `task` engine case passes with no change to what it expects.

**Deviations from plan:**

- **Assumption:** `interrupted_paths` is read before the graph-change gate, not only before the setup row. The gate's `continue` discards the saved walk, and a missing walk names every path, so a later read would let a person's edit made while questions wait pass the working-tree check. Reversible: it is one call's place in `_drive`.
