### 1. `test_a_row_with_no_graph_is_found` omits the `tables.task[10]` `task_run_complete` violation

**Site:** `devscene-flow-host/tests/test_core_agreement.py` → `def test_a_row_with_no_graph_is_found`, its expected list ending in `Violation("setup.task[0]", "phase-table: flow 'task_setup' has no graph to check")` (near line 1631).

**Failing test:** `devscene-flow-host/tests/test_core_agreement.py` — `test_a_row_with_no_graph_is_found` (reported at `tests/test_core_agreement.py:1632: AssertionError`, gate leg `13j devscene-flow-host tests`).

**Class:** Wrong behaviour

**Failure:** If the running program runs gate leg 13j's pytest over `devscene-flow-host/tests/`, then `test_a_row_with_no_graph_is_found` fails with `Left contains one more item: Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' has no graph to check")`, because `phase_table_violations` reports an eleventh task row the test's expected list does not carry.

**Failure, quoted from the log:**

```
E       assert [Violation(pa... check"), ...] == [Violation(pa... check"), ...]
E         
E         At index 10 diff: Violation(path='tables.task[10]', reason="phase-table: flow 'task_run_complete' has no graph to check") != Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' has no graph to check")
E         Left contains one more item: Violation(path='setup.task[0]', reason="phase-table: flow 'task_setup' has no graph to check")

tests/test_core_agreement.py:1632: AssertionError
================== 1 failed, 2489 passed in 502.86s (0:08:22) ==================
```

**Diagnosis.** New this round (round 1; no earlier log). The test calls `phase_table_violations(_REPO_ROOT, {})` with no graphs, so check 15 `phase-table` reports one `has no graph to check` violation per row of `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES["task"]`, then one per setup row. In the current tree that tuple has eleven rows: it ends `CLARIFICATION_DIGEST_PHASE, RUN_COMPLETE_PHASE,`, and `RUN_COMPLETE_PHASE` is `Phase("task_run_complete", (RUN_COMPLETE_ENTRY,), "[complete-drive] ")`. The test's expected literal stops at `tables.task[9]` (`task_clarification_digest`) and goes straight to `setup.task[0]`, so the checker's output is correct and the test's expectation is stale: the branch added the `task_run_complete` engine row (per `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row **A new engine row**) without updating this planted case. The checker and the phase table need no change.

**Fix.**

- [ ] In `devscene-flow-host/tests/test_core_agreement.py` → `test_a_row_with_no_graph_is_found`, insert one entry into the expected list, after the `tables.task[9]` `task_clarification_digest` entry and before the `setup.task[0]` entry:

  ```python
          Violation(
              "tables.task[10]", "phase-table: flow 'task_run_complete' has no graph to check"
          ),
  ```

  The literal is written from the rule (row index 10 of `PHASE_TABLES["task"]`, flow name `task_run_complete`, the check's `has no graph to check` reason), per `.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here` → *"Every expected value is a literal written from the rules"*. Keep the line within the package's ruff line length (wrap as the neighbouring entries do).
- [ ] Change nothing in `host/phases.py` or `tests/core_agreement.py`.

**Deviations from plan:** The fix's three-line wrapped `Violation(...)` failed `ruff format --check` (gate `devscene-flow-host lint`: "File would be reformatted" at `tests/test_core_agreement.py:1657`); the entry is written on one line, as the formatter requires and as the `tables.task[0]` entry is.
