### 4. `test_a_row_with_no_graph_is_found` expects the two-row task table

**File:** `devscene-flow-host/tests/test_core_agreement.py` (`test_a_row_with_no_graph_is_found`), the line containing `assert phase_table_violations(_REPO_ROOT, {}) == [`. It is near line 1039, which is a navigation hint only.
**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_row_with_no_graph_is_found`
**Class:** Wrong behaviour
**Failure:** If the running program runs gate 13j (`devscene-flow-host tests`), then `test_a_row_with_no_graph_is_found` fails, because the gate's summary reports `3 failed, 1386 passed` and this test expects three `has no graph to check` violations where the four-row task table yields five.

**Failure, as the log quotes it:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 71 s)
        ================== 3 failed, 1386 passed in 70.38s (0:01:10) ===================
```

The log prints a traceback only for `test_a_setup_graph_routing_a_ledger_is_found` (Finding 2). It does not name this test. This test was identified from the current tree as one of the other two failures.

**Diagnosis.** The test calls `phase_table_violations(_REPO_ROOT, {})` with an empty mapping and the default `PHASE_TABLES` / `SETUP_TABLES`. Each row in both tables therefore yields one `has no graph to check` violation, in table order: every `tables.task[i]` row first, then `setup.task[0]` (`devscene-flow-host/tests/core_agreement.py` → `phase_table_violations`, the task-table loop before the setup-table loop). Since Task 15, `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES["task"]` has four rows: `PLANNING_PHASE`, `IMPLEMENTATION_PHASE`, `PARITY_REVIEW_PHASE` and `ARCHITECTURE_REVIEW_PHASE`. The test still expects only `tables.task[0]`, `tables.task[1]` and `setup.task[0]`. The flow names `task_parity_review` and `task_architecture_review` match the violation text the log quotes for Finding 2.

This is the one test in this plan whose expected value must change. It asserts the violation for every row of the real table, so its expected list must name every row. That is not a weakening: the test checks two more rows than before.

**Suspected shared cause:** likely the same cause as Finding 2 — Task 15's four-row `PHASE_TABLES`, met by test expectations written for two rows.

**Fix.**

- [ ] Replace the expected list with these five violations, in this order, written as literals:

  ```python
  Violation("tables.task[0]", "phase-table: flow 'task_plan_writing' has no graph to check"),
  Violation(
      "tables.task[1]", "phase-table: flow 'task_implementation' has no graph to check"
  ),
  Violation(
      "tables.task[2]", "phase-table: flow 'task_parity_review' has no graph to check"
  ),
  Violation(
      "tables.task[3]", "phase-table: flow 'task_architecture_review' has no graph to check"
  ),
  Violation("setup.task[0]", "phase-table: flow 'task_setup' has no graph to check"),
  ```

- [ ] Keep the call `phase_table_violations(_REPO_ROOT, {})` unchanged.
- [ ] Keep each line within ruff's 100-character limit.

**Deviations from plan:** The plan wrapped the `tables.task[2]` violation over three lines. `ruff format` fits it on one line, and the wrapped form failed `devscene-flow-host lint` in `bash scripts/typecheck.sh` (`1 file would be reformatted`). It is written as one line. The five expected values and their order are unchanged.
