### 1. `test_a_setup_graph_routing_a_ledger_is_found` omits the skeptic review graph

**Site:** `devscene-flow-host/tests/test_core_agreement.py` → `def test_a_setup_graph_routing_a_ledger_is_found` — the graph mapping passed to `phase_table_violations`, whose last task entry is `"task_branch_review": load_graph_file(_BRANCH_GRAPH),` followed by `"task_setup": load_graph(graph),` (near line 1466, navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_graph_routing_a_ledger_is_found` (reported as `tests/test_core_agreement.py:1470: AssertionError`).

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_a_setup_graph_routing_a_ledger_is_found`, then it fails with `At index 0 diff: Violation(path='tables.task[5]', reason="phase-table: flow 'task_skeptic_review' has no graph to check") != Violation(path='setup.task[0]', ...)`.

**Failure quoted from the log:**

```
E       assert [Violation(pa...oes not own")] == [Violation(pa...oes not own")]
E         
E         At index 0 diff: Violation(path='tables.task[5]', reason="phase-table: flow 'task_skeptic_review' has no graph to check") != Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")
E         Left contains one more item: Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")

tests/test_core_agreement.py:1470: AssertionError
```

**Diagnosis (new this round):** Task 14 (commit `5140fad7`) appended `SKEPTIC_REVIEW_PHASE` (flow `task_skeptic_review`) as the sixth row of `PHASE_TABLES["task"]` in `devscene-flow-host/src/devscene_flow_host/host/phases.py`. This test calls `phase_table_violations` with the default tables (the real `PHASE_TABLES`) but a hand-built graph mapping that predates that row and carries no `task_skeptic_review` key. `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations` appends `phase-table: flow '<flow>' has no graph to check` for every task row whose flow is missing from `graphs` (`graph = graphs.get(row.flow)` / `if graph is None:`), before it walks the setup rows — so the extra `tables.task[5]` violation lands at index 0 ahead of the one the case expects. The production code is correct; the test's graph set is stale. `_real_graphs()` in the same file already carries `"task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH)`.

**Fix:** In `test_a_setup_graph_routing_a_ledger_is_found`, add `"task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH),` to the graph mapping, after `"task_branch_review": load_graph_file(_BRANCH_GRAPH),` and before `"task_setup": load_graph(graph),`. Leave the expected list unchanged: the single `setup.task[0]` violation is still the only one this case pins.

- [ ] Add the `task_skeptic_review` entry to the mapping.
- [ ] Leave the expected `Violation("setup.task[0]", …)` literal as written.
