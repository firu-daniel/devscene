# Test Fix Plan: feat_implemented_branch_reviews — task round 1

## Context

**Branch:** `feat_implemented_branch_reviews`
**Test log:** `harness-runs/test_run_logs/feat_implemented_branch_reviews/task_round_1.log`
**Summary:** The typecheck gate passed. The test gate failed on two of its legs: 6a, because a committed architecture review contains an absolute machine path, and 13j, because three `devscene-flow-host` tests in `tests/test_core_agreement.py` still expect the two-row task phase table that Task 15 extended to four rows.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the fix loop.** The loop works through the `[ ]` entries below from top to bottom, and the commit step flips each one to `[x]` when that fix's commit lands. `[ ]` markers anywhere else, such as sub-step bullets inside per-finding files, are informational only. They are never the iteration source.

Each entry maps to one self-contained `feat_implemented_branch_reviews_task_round_1/finding_<K>.md` file. The order is lowest blast radius first. Findings 2–4 probably share one cause: the four-row `PHASE_TABLES` from Task 15. Each failing test still keeps its own entry.

1. [x] **Finding 1** — Replace the absolute machine path in architecture review 1 with the repo-relative `plugin/instructions/finding_grades.md`. _(layer: general)_
2. [ ] **Finding 2** — `test_a_setup_graph_routing_a_ledger_is_found` passes no graphs for the two new review rows. _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — `test_a_setup_row_whose_flow_has_no_core_is_found` passes no graphs for the two new review rows. _(layer: devscene-flow-host)_
4. [ ] **Finding 4** — `test_a_row_with_no_graph_is_found` expects three no-graph violations where the four-row table yields five. _(layer: devscene-flow-host)_

---

## Must Fix

### 1. Architecture review 1 names an absolute machine path
→ [finding_1.md](feat_implemented_branch_reviews_task_round_1/finding_1.md)

### 2. `test_a_setup_graph_routing_a_ledger_is_found` omits the review-row graphs
→ [finding_2.md](feat_implemented_branch_reviews_task_round_1/finding_2.md)

### 3. `test_a_setup_row_whose_flow_has_no_core_is_found` omits the review-row graphs
→ [finding_3.md](feat_implemented_branch_reviews_task_round_1/finding_3.md)

### 4. `test_a_row_with_no_graph_is_found` expects the two-row task table
→ [finding_4.md](feat_implemented_branch_reviews_task_round_1/finding_4.md)

---

## Not fixable on this branch

None.

The log reports the skipped legs 13d (container tests, not opted in) and 14d (zizmor not available), plus the `== gates this script cannot run` block. None of these is a failure, so none yields a finding.

---

## Source failures

This is round 1 and the prompt names no earlier log, so no failure is classified as *new this round* or *persisting*.

- **Gate `typecheck`** (`commands.typecheck`): exited 0. No failure.
- **Gate `test`** (`commands.test`): exited 1. The log's run-gates summary reports `run-gates: 2 failed, 29 passed`:
  - **6a no machine paths**: `./harness-runs/architecture_reviews/feat_implemented_branch_reviews/review_1.md:16:` → **Finding 1**. Round 1, not classified.
  - **13j devscene-flow-host tests** (`3 failed, 1386 passed`):
    - `tests/test_core_agreement.py::test_a_setup_graph_routing_a_ledger_is_found` (the log's traceback, `tests/test_core_agreement.py:1089: AssertionError`) → **Finding 2**. Round 1, not classified.
    - The log does not name the other two failing tests; it gives only the count. They were identified by checking every `phase_table_violations` caller in the current tree against the four-row `PHASE_TABLES`:
      - `tests/test_core_agreement.py::test_a_setup_row_whose_flow_has_no_core_is_found` → **Finding 3**. Round 1, not classified.
      - `tests/test_core_agreement.py::test_a_row_with_no_graph_is_found` → **Finding 4**. Round 1, not classified.
