### 1. Setup-row-without-core case passes no `task_implementation` graph

**Site:** `devscene-flow-host/tests/test_core_agreement.py`, `def test_a_setup_row_whose_flow_has_no_core_is_found` and its graph map `{"task_plan_writing": _real_graph(), "other_setup": _real_setup_graph()}` (near line 927, a navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_row_whose_flow_has_no_core_is_found`

**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_setup_row_whose_flow_has_no_core_is_found` fails with `tests/test_core_agreement.py:930: AssertionError`.

**Failure quoted from the log:**

```
        tests/test_core_agreement.py:930: AssertionError
```

The log cuts off this failure's name and diff. Line 930 is the `assert phase_table_violations(` line of this test in the current tree.

**Diagnosis (new this round):** Task 12 (`3e4fa7e8`) changed `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES` to `{"task": (PLANNING_PHASE, IMPLEMENTATION_PHASE)}`. `IMPLEMENTATION_PHASE`'s flow is `IMPLEMENTATION_FLOW`, which the log shows as `'task_implementation'`. This test keeps the default `tables=PHASE_TABLES`, but its graph map has no `task_implementation` key. So `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations` adds `Violation("tables.task[1]", "phase-table: flow 'task_implementation' has no graph to check")` (the `graph = graphs.get(row.flow)` / `if graph is None:` branch). It adds that violation before the setup loop runs, so the actual list starts with it, ahead of the one expected `setup.task[0]` violation. Finding 2's log diff shows the same extra item.

**Fix:**

- [ ] Add `"task_implementation": _real_loop_graph()` to the graph map, so it reads `{"task_plan_writing": _real_graph(), "task_implementation": _real_loop_graph(), "other_setup": _real_setup_graph()}`.
- [ ] Leave the expected list, the single `setup.task[0]` "has no core in CORE_FOR_FLOW" violation, unchanged. Do not change `PHASE_TABLES` or `phase_table_violations`: the new row is the intended Task 12 change, and the test is what has fallen behind it.
