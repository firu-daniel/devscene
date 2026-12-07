### 3. `test_a_setup_row_whose_flow_has_no_core_is_found` omits the review-row graphs

**File:** `devscene-flow-host/tests/test_core_agreement.py` (`test_a_setup_row_whose_flow_has_no_core_is_found`), the dict that contains `"other_setup": _real_setup_graph(),`. It is near line 1069, which is a navigation hint only.
**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_row_whose_flow_has_no_core_is_found`
**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_setup_row_whose_flow_has_no_core_is_found` fails, because the gate's summary reports `3 failed, 1386 passed` and this test's expected list lacks the two `has no graph to check` violations that the four-row task table now yields.

**Failure, as the log quotes it:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 71 s)
        ================== 3 failed, 1386 passed in 70.38s (0:01:10) ===================
```

The log prints a traceback only for `test_a_setup_graph_routing_a_ledger_is_found` (Finding 2). It does not name this test. This test was identified from the current tree as one of the other two failures.

**Diagnosis.** Task 15 extended `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES["task"]` to four rows. Rows `tables.task[2]` and `tables.task[3]` have the flows `task_parity_review` and `task_architecture_review`. This test calls `phase_table_violations` with the default `tables`, and its mapping holds only `task_plan_writing`, `task_implementation` and `other_setup`. In `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations`, the `graph = graphs.get(row.flow)` / `if graph is None:` branch of the task-table loop therefore appends `Violation("tables.task[2]", "phase-table: flow 'task_parity_review' has no graph to check")` and `Violation("tables.task[3]", "phase-table: flow 'task_architecture_review' has no graph to check")`. Both come before the one `setup.task[0]` no-core violation the test expects. Task 15 did not edit this file.

**Suspected shared cause:** likely the same cause as Finding 2 — Task 15's four-row `PHASE_TABLES`, met by a test mapping that holds no graph for the two review flows.

**Fix.** Edit the test's input. Do not edit its expected value.

- [ ] In the `phase_table_violations(...)` call, add these entries to the graph mapping, after `"task_implementation": _real_loop_graph(),`:

  ```python
  "task_parity_review": load_graph_file(_PARITY_GRAPH),
  "task_architecture_review": load_graph_file(_ARCH_GRAPH),
  ```

- [ ] Leave the expected list unchanged: the single `Violation("setup.task[0]", "phase-table: flow 'other_setup' has no core in CORE_FOR_FLOW")`.
- [ ] Do not change `phase_table_violations`, `PHASE_TABLES` or either review graph.
