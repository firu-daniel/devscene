# Skeptic Review: feat_user_review_ui_test_plan_driver

## Context

**Branch:** `feat_user_review_ui_test_plan_driver`
**Date:** 2026-12-20
**Base:** `origin/dev`

**What was reviewed.** The whole-branch diff `origin/dev...HEAD`, 65 files across the `cli`, `devscene-flow-host`, `plugin` and `general` layers. 38 run-artifact files excluded from the reviewed diff. The review read the hunks of these modules, and opened callers and siblings where a hunk could not be judged alone:
- the new `host` modules `ui_test_plan_dispatch.py`, `ui_test_plan_step.py`, `ui_test_plan_exits.py`, `ui_test_plan_run.py` and `open_ui_test_update.py`, with their park templates;
- `records/ui_test_plan_parks.py`;
- the edits to `engine_run.py`, `phases.py`, `entry_ticks.py`, `fix_item_entry.py`, `row_walk.py` and `commit_points.py`;
- the graph `user_review_ui_test_plan.graph.json`;
- the watcher's hand-off prompt and readiness list;
- the plugin's hand-off text.

**De-duplicated against:**
- the committed code review `harness-runs/code_reviews/feat_user_review_ui_test_plan_driver_code_review.md`, findings 1–3;
- the architecture review `harness-runs/architecture_branch_reviews/feat_user_review_ui_test_plan_driver_arch_review.md`, finding 1, the `EngineRequest.row_ran` third in-memory fact.

No parity review exists, because `phases.parity` is `false`. No `**Assumption:**` line exists under `harness-runs/task_plans/feat_user_review_ui_test_plan_driver/`. The planning rounds' incidental-findings sections hold `None.`

**Adversarial checks, verified first-hand.**
- **Wiring (check 1).**
  - The row's runner, `_ROW_RUNNERS` → `_run_ui_test_plan_row`, is in place.
  - So is its resolved arm, `_function_row_resolved(..., UI_TEST_PLAN_ENTRY, call_is_open=True)`.
  - Step 3 reaches `unfinished_update_paths` through `_left_by_an_earlier_drive`.
  - The record is written by `UiTestPlanExecutor` and read by `commit_ui_test_update`.
  - The watcher's `planning_driver_ready` requires `user_review_fixes_instructions_core.md`.
  - The block that file's QA.0 fence holds has exactly the five tokens `UiTestPlanPromptBuilder` fills.
- **Runtime addresses (check 2).** `graph.paths` `ui_test_index` and `ui_test_files` render to the same strings as `records/branch_artifacts.py` → `UI_TEST_INDEX` and `UI_TEST_FILES_TEMPLATE`, and to the wrapper's `ui-test-plan` stage set (`unit-commit-lib.sh` → `ucl_artifact`). The fix plan path takes `{round_suffix}` through `bind_review_round`.
- **Citations (check 3).** Each cited symbol and heading resolves. Examples: `dispatch_block`, `answered_pairs_text`, `STILL_PARKED_LINE`, `origin_node` and `function_origin`, and `### QA.0 Update the UI-test plan` under `## Phase QA — UI-test augment + QA loop`.
- **The Done summary's history rule (check 4).** The rule holds. `R3` lands as a `ledger-flip` commit, `chore: Flow progress R3 for <branch>`, so the fork's newest-first scan stops at this round. A changed plan lands as `chore: Add UI-test plan for <branch>` with `--flip RU`, and nothing-to-add or `no_ui` as `chore: Flow progress RU for <branch>`.
- **Ordering (check 5).** The order of the record's writes and clears, the `redo` route and the first-dispatch exemption (`first_exempt=not worked_in_this_drive`, with `UiTestPlanBoundary` answering `None` for call-only sets) all hold.
- **The job's state bundle.** It carries the new `open_ui_test_update/` record. The bundle layout comment above `hr_remote_bundle_write` in `cli/templates/scripts/lib/harness-run-lib.sh` takes every `<enc>.json` under `.flow_walker_state/`, at any depth, and names no subdirectory.

**Headline conclusion.** One net-new finding, a Should Fix. Two of the update's park templates tell the person answering that an uncommitted plan edit "is dropped". With the update's record already cleared, the next launch's working-tree check parks the round on such an edit instead.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Say what the next launch does with an uncommitted plan edit in the questions and not-done park templates _(layer: devscene-flow-host)_

## Should Fix

### 1. The writer's questions park and not-done park say an uncommitted plan edit "is dropped", but the next launch parks on it instead
→ [finding_1.md](feat_user_review_ui_test_plan_driver_skeptic_review/finding_1.md)
