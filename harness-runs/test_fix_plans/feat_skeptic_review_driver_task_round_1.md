# Test Fix Plan: feat_skeptic_review_driver — task round 1

## Context

**Branch:** `feat_skeptic_review_driver`
**Test log:** `harness-runs/test_run_logs/feat_skeptic_review_driver/task_round_1.log`
**Summary:** The typecheck gate passed; the test gate failed on exactly one leg, gate 13j (`devscene-flow-host tests`, "3 failed, 1565 passed"), because three cases in `devscene-flow-host/tests/test_core_agreement.py` still hand-build the five-row task phase table's graph set, while Task 14 (commit `5140fad7`) added `SKEPTIC_REVIEW_PHASE` as `tables.task[5]` in `devscene-flow-host/src/devscene_flow_host/host/phases.py` → `PHASE_TABLES`.

The log reports only one of the three failing cases by its assertion (`tests/test_core_agreement.py:1470`); the other two were identified by reading the current tree: they are the only cases in that file that call `phase_table_violations` with the real `PHASE_TABLES` and a graph mapping that lacks `task_skeptic_review` (Findings 2 and 3). The `SKIPPED` legs 13d and 14d are not failures and yield no finding.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the fix loop.** The loop walks the `[ ]` entries below top-to-bottom; `[ ]` markers anywhere else (sub-step bullets inside the per-finding files) are informational only and are never the iteration source.

Each entry resolves to a self-contained `harness-runs/test_fix_plans/feat_skeptic_review_driver_task_round_1/finding_<K>.md`. All three are test-only edits to one file with the same blast radius; the log-named case comes first.

1. [x] **Finding 1** — `test_a_setup_graph_routing_a_ledger_is_found` passes no `task_skeptic_review` graph, so an extra `tables.task[5]` violation appears. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — `test_a_row_with_no_graph_is_found` expects five task-row violations; the table now has six. _(layer: devscene-flow-host)_
3. [x] **Finding 3** — `test_a_setup_row_whose_flow_has_no_core_is_found` passes no `task_skeptic_review` graph, so an extra `tables.task[5]` violation appears. _(layer: devscene-flow-host)_

---

## Must Fix

### 1. `test_a_setup_graph_routing_a_ledger_is_found` omits the skeptic review graph
→ [finding_1.md](feat_skeptic_review_driver_task_round_1/finding_1.md)

### 2. `test_a_row_with_no_graph_is_found` expects no violation for the sixth task row
→ [finding_2.md](feat_skeptic_review_driver_task_round_1/finding_2.md)

### 3. `test_a_setup_row_whose_flow_has_no_core_is_found` omits the skeptic review graph
→ [finding_3.md](feat_skeptic_review_driver_task_round_1/finding_3.md)

---

## Not fixable on this branch

None.

---

## Source failures

Earlier logs: none, so every failure below is classed **new this round**.

- **Gate `typecheck`** — `== run-test-suite.sh: gate typecheck exited 0 ==`: passed; no failure.
- **Gate `test`** — `== run-test-suite.sh: gate test exited 1 ==`, from `run-gates: 1 failed, 30 passed` / `- 13j devscene-flow-host tests`:
  - **13j devscene-flow-host tests** (`FAIL  13j devscene-flow-host tests (exit 1, 100 s)`, `3 failed, 1565 passed`) — new this round → Findings 1, 2, 3.
    - `tests/test_core_agreement.py:1470: AssertionError` (`test_a_setup_graph_routing_a_ledger_is_found`) — new this round → **Finding 1**.
    - The two further failed cases the `3 failed` count includes, not named in the log; identified from the tree as `test_a_row_with_no_graph_is_found` → **Finding 2** and `test_a_setup_row_whose_flow_has_no_core_is_found` → **Finding 3** — new this round.
