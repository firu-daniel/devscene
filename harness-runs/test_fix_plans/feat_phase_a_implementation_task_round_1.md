# Test Fix Plan: feat_phase_a_implementation — task round 1

## Context

- **Branch:** `feat_phase_a_implementation`
- **Log:** `harness-runs/test_run_logs/feat_phase_a_implementation/task_round_1.log`
- **Summary:** The typecheck gate passed; the test gate failed only at gate 13j (`devscene-flow-host tests`), where three `tests/test_core_agreement.py` phase-table cases fail. Task 12 (`3e4fa7e8`) added `IMPLEMENTATION_PHASE` as a second `task` row of `PHASE_TABLES`, and these cases still pass a graph map without a `task_implementation` graph, so the check now also reports `tables.task[1]` as having no graph.

The log quotes the tails of two failures and the count `3 failed, 1312 passed`. The first failure's name and the start of the second's traceback are cut off; the three findings below come from reading the current tree for every `phase_table_violations` case that uses the default `tables=PHASE_TABLES` with a graph map that has no `task_implementation` key. Exactly three cases do that, which matches the count.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else in this plan or its per-finding files are informational only.

1. [x] **Finding 1** — `test_a_setup_row_whose_flow_has_no_core_is_found` misses the implementation row's graph. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — `test_a_setup_graph_routing_a_ledger_is_found` misses the implementation row's graph. _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — `test_a_row_with_no_graph_is_found` does not expect the implementation row's violation. _(layer: devscene-flow-host)_

## Must Fix

### 1. Setup-row-without-core case passes no `task_implementation` graph
→ [finding_1.md](feat_phase_a_implementation_task_round_1/finding_1.md)

### 2. Setup-graph-routing-a-ledger case passes no `task_implementation` graph
→ [finding_2.md](feat_phase_a_implementation_task_round_1/finding_2.md)

### 3. Row-with-no-graph case omits the `tables.task[1]` violation
→ [finding_3.md](feat_phase_a_implementation_task_round_1/finding_3.md)

## Not fixable on this branch

None.

## Source failures

Earlier logs: none, so every failure is classed *new this round* (there is no earlier round to compare against).

- **Gate `typecheck`:** passed (`exited 0`). No failures.
- **Gate `test`:** exited 1. `run-gates: 1 failed, 30 passed`, and the failing gate is `13j devscene-flow-host tests`.
  - `tests/test_core_agreement.py:930: AssertionError`, from `test_a_setup_row_whose_flow_has_no_core_is_found`. → **Finding 1**. New this round.
  - `test_a_setup_graph_routing_a_ledger_is_found` (`tests/test_core_agreement.py:943: AssertionError`). → **Finding 2**. New this round.
  - The third failure in `3 failed, 1312 passed` is not quoted in the log. From the tree, it is `test_a_row_with_no_graph_is_found`. → **Finding 3**. New this round.
- Skipped, not failures: `13d Python container tests` (not opted in) and `14d zizmor over the rendered workflows` (zizmor 1.30.1 unavailable). Neither yields a finding.
