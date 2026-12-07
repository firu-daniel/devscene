### 2. `test_a_setup_graph_routing_a_ledger_is_found` omits the review-row graphs

**File:** `devscene-flow-host/tests/test_core_agreement.py` (`test_a_setup_graph_routing_a_ledger_is_found`), the dict that contains `"task_setup": load_graph(graph),`. It is near line 1085, which is a navigation hint only.
**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_graph_routing_a_ledger_is_found`
**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_setup_graph_routing_a_ledger_is_found` fails with `At index 0 diff: Violation(path='tables.task[2]', reason="phase-table: flow 'task_parity_review' has no graph to check") != Violation(path='setup.task[0]', ...)`.

**Failure, as the log quotes it:**

```
        E       assert [Violation(pa...oes not own")] == [Violation(pa...oes not own")]
        E         At index 0 diff: Violation(path='tables.task[2]', reason="phase-table: flow 'task_parity_review' has no graph to check") != Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")
        E         Left contains 2 more items, first extra item: Violation(path='tables.task[3]', reason="phase-table: flow 'task_architecture_review' has no graph to check")
        tests/test_core_agreement.py:1089: AssertionError
```

**Diagnosis.** Task 15 (`feat: Task 15 — Add the two review rows to the task engine's`) added `PARITY_REVIEW_PHASE` and `ARCHITECTURE_REVIEW_PHASE` to `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES["task"]`. The table now has four rows: planning, implementation, parity review and architecture review. `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations` walks the default `tables=PHASE_TABLES`. For each row whose `flow` has no entry in the `graphs` mapping, it appends `Violation(at, "phase-table: flow '<flow>' has no graph to check")`. This test calls the function with the default tables, but its mapping holds only `task_plan_writing`, `task_implementation` and `task_setup`. Rows `tables.task[2]` and `tables.task[3]` therefore add two violations ahead of the `setup.task[0]` violation the test is about. Task 15 did not edit `tests/test_core_agreement.py`. The production code is correct. The test's input mapping is stale.

**Suspected shared cause:** likely the same cause as Finding 3 — Task 15's four-row `PHASE_TABLES`, met by a test mapping that holds no graph for the two review flows.

**Fix.** Edit the test's input. Do not edit its expected value, which keeps exactly one `setup.task[0]` violation.

- [ ] In the `phase_table_violations(...)` call, add these two entries to the graph mapping, alongside `"task_implementation": _real_loop_graph(),`. They use the module-level paths `_real_graphs()` already uses:

  ```python
  "task_parity_review": load_graph_file(_PARITY_GRAPH),
  "task_architecture_review": load_graph_file(_ARCH_GRAPH),
  ```

- [ ] Leave the expected list unchanged: the single `Violation("setup.task[0]", "phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")`.
- [ ] Do not change `phase_table_violations`, `PHASE_TABLES` or either review graph.
