### 2. Setup-graph-routing-a-ledger case passes no `task_implementation` graph

**Site:** `devscene-flow-host/tests/test_core_agreement.py`, `def test_a_setup_graph_routing_a_ledger_is_found` and its graph map `{"task_plan_writing": _real_graph(), "task_setup": load_graph(graph)}` (near line 939, a navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_graph_routing_a_ledger_is_found`

**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_setup_graph_routing_a_ledger_is_found` fails with `At index 0 diff: Violation(path='tables.task[1]', reason="phase-table: flow 'task_implementation' has no graph to check") != Violation(path='setup.task[0]', ...)`.

**Failure quoted from the log:**

```
        E       assert [Violation(pa...oes not own")] == [Violation(pa...oes not own")]
        E         
        E         At index 0 diff: Violation(path='tables.task[1]', reason="phase-table: flow 'task_implementation' has no graph to check") != Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")
        E         Left contains one more item: Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' routes ledger 'P0' at nodes.check_task_prompt.outcomes.present, which its row does not own")
        E         Use -v to get more diff
        
        tests/test_core_agreement.py:943: AssertionError
```

**Diagnosis (new this round):** This has the same cause as Finding 1. `PHASE_TABLES["task"]` now holds a second row, `IMPLEMENTATION_PHASE` (flow `task_implementation`). This test passes the default tables with no `task_implementation` graph, so `phase_table_violations` reports `tables.task[1]` before the expected `setup.task[0]` violation. The diff shows exactly that.

**Suspected shared cause:** likely the same cause as Finding 1 — Task 12 added a second `task` phase row that the test's graph map does not cover.

**Fix:**

- [ ] Add `"task_implementation": _real_loop_graph()` to the graph map passed to `phase_table_violations`, so it reads `{"task_plan_writing": _real_graph(), "task_implementation": _real_loop_graph(), "task_setup": load_graph(graph)}`.
- [ ] Leave the expected single `setup.task[0]` "routes ledger 'P0'" violation unchanged.
