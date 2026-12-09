### 2. `test_a_row_with_no_graph_is_found` expects no violation for the sixth task row

**Site:** `devscene-flow-host/tests/test_core_agreement.py` → `def test_a_row_with_no_graph_is_found` — the expected list, whose last task entry is `Violation("tables.task[4]", "phase-table: flow 'task_branch_review' has no graph to check"),` followed by `Violation("setup.task[0]", "phase-table: flow 'task_setup' has no graph to check"),` (near line 1412, navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_row_with_no_graph_is_found` (not named in the log; one of the `3 failed` gate 13j counts, identified from the tree).

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_a_row_with_no_graph_is_found`, then `phase_table_violations(_REPO_ROOT, {})` returns a `Violation("tables.task[5]", "phase-table: flow 'task_skeptic_review' has no graph to check")` the expected list does not hold, and the assertion fails — gate 13j reports `FAIL  13j devscene-flow-host tests (exit 1, 100 s)` with `3 failed, 1565 passed`.

**Failure quoted from the log:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 100 s)
        ================== 3 failed, 1565 passed in 100.00s (0:01:39) ==================
```

The log prints this case's assertion detail nowhere; the quote above is the gate's count that includes it.

**Diagnosis (new this round):** The case passes an empty graph mapping, so `devscene-flow-host/tests/core_agreement.py` → `phase_table_violations` emits one `has no graph to check` violation per task row of the real `PHASE_TABLES`, then one for the setup row. Task 14 (commit `5140fad7`) made the task table six rows long by appending `SKEPTIC_REVIEW_PHASE` (`devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`), so the function now returns a `tables.task[5]` violation for `task_skeptic_review` between `tables.task[4]` and `setup.task[0]`; the expected list still has five task entries. The production code is correct; the expected literal is stale.

**Fix:** In `test_a_row_with_no_graph_is_found`, insert `Violation("tables.task[5]", "phase-table: flow 'task_skeptic_review' has no graph to check"),` into the expected list immediately after the `tables.task[4]` (`task_branch_review`) entry and before the `setup.task[0]` entry. Write it as a literal from the rule (the row index and the flow name), and wrap it the way the file's ruff line length requires, as the neighbouring entries are.

- [ ] Insert the `tables.task[5]` literal in order.

**Suspected shared cause:** likely the same cause as Finding 1 — both cases predate the sixth `PHASE_TABLES["task"]` row Task 14 added.
