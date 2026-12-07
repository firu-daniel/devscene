### 3. Row-with-no-graph case omits the `tables.task[1]` violation

**Site:** `devscene-flow-host/tests/test_core_agreement.py`, `def test_a_row_with_no_graph_is_found` and its `assert phase_table_violations(_REPO_ROOT, {}) == [` (near line 900, a navigation hint only).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_row_with_no_graph_is_found`

**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_row_with_no_graph_is_found` fails, because the actual list holds a `tables.task[1]` "has no graph to check" violation that the expected two-item list leaves out. This is the third failure in the log's `3 failed, 1312 passed`.

**Failure quoted from the log:**

```
        ================== 3 failed, 1312 passed in 63.06s (0:01:03) ===================
```

The log does not quote this failure's own traceback: its output is cut off above the line-930 tail. It is identified from the current tree as the only other `phase_table_violations` case that uses the default `PHASE_TABLES` with a graph map lacking `task_implementation`.

**Diagnosis (new this round):** The test passes an empty graph map, so every row of every table reports "has no graph to check". With `PHASE_TABLES["task"] == (PLANNING_PHASE, IMPLEMENTATION_PHASE)`, `phase_table_violations` now returns three violations in this order: `tables.task[0]` (`task_plan_writing`), `tables.task[1]` (`task_implementation`) and `setup.task[0]` (`task_setup`). The test still expects only the first and last.

**Suspected shared cause:** likely the same cause as Finding 1 — Task 12 added a second `task` phase row that the test's expectation does not account for.

**Fix:**

- [ ] The test's point is that every row with no graph is found, so extend the expected list instead of supplying a graph. Insert `Violation("tables.task[1]", "phase-table: flow 'task_implementation' has no graph to check"),` between the existing `tables.task[0]` and `setup.task[0]` entries.
- [ ] Do not change `PHASE_TABLES` or `phase_table_violations`.
- [ ] If this test turns out already to pass, close the finding on the already-passing route. That would mean the third failure was a different test, and Findings 1 and 2 are unaffected.
