# Test Fix Plan: chore_remove_run_mode — task round 1

## Context

- **Branch:** `chore_remove_run_mode`
- **Test log:** `harness-runs/test_run_logs/chore_remove_run_mode/task_round_1.log` (no earlier rounds)
- **Summary:** The typecheck gate passed. The test gate failed on one leg, 13j (devscene-flow-host tests): `test_p2_resolved_makes_a_p2_loop_step_unusable` in `devscene-flow-host/tests/test_planning_entry.py` fails because this branch added a `ledger_p2_skipped` skip to `ui_writer` in the graph, and that skip bypasses the test's planted setup.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. Any `[ ]` marker elsewhere in this plan or in its per-finding files is informational only.

1. [x] **Finding 1** — Re-plant `test_p2_resolved_makes_a_p2_loop_step_unusable` so the saved walk is a `ui_writer` dispatch again. _(layer: devscene-flow-host)_

## Must Fix

### 1. Re-plant `test_p2_resolved_makes_a_p2_loop_step_unusable` so the saved walk is a `ui_writer` dispatch again

→ [finding_1.md](chore_remove_run_mode_task_round_1/finding_1.md)

## Not fixable on this branch

None.

## Source failures

- **Gate `typecheck`** (`commands.typecheck`): exited 0, with no failures.
- **Gate `test`** (`commands.test`): exited 1. One failure:
  - `13j devscene-flow-host tests`, failing in `tests/test_planning_entry.py::test_p2_resolved_makes_a_p2_loop_step_unusable`. Mapped to **Finding 1**. Class: *new this round*. This is the first round, so there is no earlier log. The failure was caused by this branch's change to `cli/templates/scripts/flows/task_plan_writing.graph.json`.

The legs reported `SKIPPED` (`13d` Python container tests, `14d` zizmor) and the gates listed under "gates this script cannot run" are neither failures nor passes. They yield no finding.
