### Task 8 — Give the round's tests their place in the table

**Goal:** The `user_review` engine's table has a row for `R4`, and the suite that holds every graph to the plugin's text and the flow host's functions holds the new graph too.

**Depends on:** Task 1's graph `cli/templates/scripts/flows/user_review_interactive_tests.graph.json`. Task 3: `REVIEW_INTERACTIVE_TESTS_FLOW` in `host/interactive_tests_flow.py`.

**Where this task stops.** Task 9 gives the row its runner. Until then a `user_review` drive that reaches the row is a `ValueError`, so the drive suites named below pass only once Task 9 has landed, and the typed suites once Tasks 12 to 14 have.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/phases.py`
- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_phases.py`
- `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] `phases.py`: `REVIEW_INTERACTIVE_TESTS_PHASE`, flow `REVIEW_INTERACTIVE_TESTS_FLOW`, entry `R4`, narration `[roundtests-drive] `, between `UI_TEST_PLAN_PHASE` and `REVIEW_RUN_GATES_PHASE`. The docstring no longer lists `R4` among the ids with no row: only the screen's `P0` and `R0` are left.
- [ ] `core_agreement.py`: the flow's `CORE_FOR_FLOW` row, the orchestration core, since the user-review core runs that core's Phase E, and its `_FUNCTION_TABLES` entry. The rules keyed by `INTERACTIVE_TESTS_FLOW` for `landed_wrong` parks apply to it as well.
- [ ] Check `tests-round-cap` runs for the new flow too. For it, it also holds `ROUND_CAP` to the `MAX_QA_ROUNDS` value under the user-review core's `### QA.1+ Run the QA loop (Phase E, E.0–E.4)`; a core that states none is a finding.
- [ ] `test_core_agreement.py`: the graph's load, and one planted violation, a differing value in the user-review core. `test_phases.py`: the new row, and that no engine but for the screen's ids has an id without a row.
- [ ] `test_run_driver_command.py`: the new flow in its literal list of the engine's graphs, and `[run-drive] phase user_review_interactive_tests: resolved` in each whole-log expectation of a round, between the lines of the update and of the gates. The same literals in `test_engine_run.py`, `test_terminal_review_round.py` and `test_terminal_round_starts.py` belong to Tasks 9, 10 and 13.

**Verification:**

- `core_agreement_violations` answers nothing for the shipped graph.
- The digest of a `user_review` run covers the new graph, since `table_graph_files` lists every row, and a headless and a typed drive compute the same one.
