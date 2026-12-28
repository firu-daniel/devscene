# Test Fix Plan: feat_terminal_review_round_statistics_and_observations_on_graphs — task round 1

## Context

- **Branch:** `feat_terminal_review_round_statistics_and_observations_on_graphs`
- **Test log:** `harness-runs/test_run_logs/feat_terminal_review_round_statistics_and_observations_on_graphs/task_round_1.log`
- **Summary:** The typecheck gate passed; the test gate failed at gate 13j (`devscene-flow-host` tests), where six cases of two test functions expect a newer review file's round to start once the older round's gates pass, while the branch now finishes the older round's statistics and observations first.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop; `[ ]` markers elsewhere are informational only.

1. [x] **Finding 1** — Resolve the closing steps before the newer round in the fixes suite. _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Resolve the closing steps before the newer round in the UI-test plan suite. _(layer: devscene-flow-host)_

## Must Fix

### 1. Resolve the closing steps before the newer round in the fixes suite
→ [finding_1.md](feat_terminal_review_round_statistics_and_observations_on_graphs_task_round_1/finding_1.md)

### 2. Resolve the closing steps before the newer round in the UI-test plan suite
→ [finding_2.md](feat_terminal_review_round_statistics_and_observations_on_graphs_task_round_1/finding_2.md)

## Not fixable on this branch

None.

## Source failures

Gate `test` (`commands.test`), exited 1, through its leg `13j devscene-flow-host tests`. Every failure is new this round: there is no earlier log.

- `tests/test_terminal_fixes_users_changes.py::test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates[before-the-screen-run-copy]` → Finding 1 (new this round)
- `tests/test_terminal_fixes_users_changes.py::test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates[before-the-screen-main-checkout]` → Finding 1 (new this round)
- `tests/test_terminal_fixes_users_changes.py::test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates[during-the-screen-run-copy]` → Finding 1 (new this round)
- `tests/test_terminal_fixes_users_changes.py::test_a_newer_review_file_beside_an_edited_prompt_waits_for_the_older_rounds_gates[during-the-screen-main-checkout]` → Finding 1 (new this round)
- `tests/test_terminal_ui_test_plan_users_changes.py::test_a_newer_review_file_dropped_while_the_writer_is_out_waits_for_the_older_rounds_gates[run-copy]` → Finding 2 (new this round)
- `tests/test_terminal_ui_test_plan_users_changes.py::test_a_newer_review_file_dropped_while_the_writer_is_out_waits_for_the_older_rounds_gates[main-checkout]` → Finding 2 (new this round)
