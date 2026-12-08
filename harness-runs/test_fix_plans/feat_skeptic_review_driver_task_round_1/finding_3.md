### 3. `test_a_setup_row_whose_flow_has_no_core_is_found` omits the skeptic review graph

**Site:** `devscene-flow-host/tests/test_core_agreement.py` → `def test_a_setup_row_whose_flow_has_no_core_is_found` — the graph mapping passed to `phase_table_violations`, whose last task entry is `"task_branch_review": load_graph_file(_BRANCH_GRAPH),` followed by `"other_setup": _real_setup_graph(),` (near line 1447, navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_setup_row_whose_flow_has_no_core_is_found` (not named in the log; one of the `3 failed` gate 13j counts, identified from the tree).

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_a_setup_row_whose_flow_has_no_core_is_found`, then `phase_table_violations` returns `Violation("tables.task[5]", "phase-table: flow 'task_skeptic_review' has no graph to check")` ahead of the expected `Violation("setup.task[0]", "phase-table: flow 'other_setup' has no core in CORE_FOR_FLOW")`, and the assertion fails — gate 13j reports `FAIL  13j devscene-flow-host tests (exit 1, 100 s)` with `3 failed, 1565 passed`.

**Failure quoted from the log:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 100 s)
        ================== 3 failed, 1565 passed in 100.00s (0:01:39) ==================
```

The log prints this case's assertion detail nowhere; the quote above is the gate's count that includes it.

**Diagnosis (new this round):** The case overrides only `setup_tables`, so the task table is the real `PHASE_TABLES["task"]`, which Task 14 (commit `5140fad7`) extended with `SKEPTIC_REVIEW_PHASE` (`devscene-flow-host/src/devscene_flow_host/host/phases.py`). Its hand-built graph mapping has no `task_skeptic_review` key, so `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations` emits `has no graph to check` for `tables.task[5]` before it reaches the setup row the case is about — the same mechanism the log shows for Finding 1. The production code is correct; the test's graph set is stale.

**Fix:** In `test_a_setup_row_whose_flow_has_no_core_is_found`, add `"task_skeptic_review": load_graph_file(_SKEPTIC_GRAPH),` to the graph mapping, after `"task_branch_review": load_graph_file(_BRANCH_GRAPH),` and before `"other_setup": _real_setup_graph(),`. Leave the expected list unchanged.

- [ ] Add the `task_skeptic_review` entry to the mapping.
- [ ] Leave the expected `Violation("setup.task[0]", …)` literal as written.

**Suspected shared cause:** likely the same cause as Finding 1 — the identical hand-built graph mapping missing the sixth task row's graph.
