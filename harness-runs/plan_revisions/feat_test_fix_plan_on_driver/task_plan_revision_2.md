# Task plan revision — round 2

Findings: `harness-runs/architecture_reviews/feat_test_fix_plan_on_driver/review_1.md`, `harness-runs/task_plan_reviews/feat_test_fix_plan_on_driver/review_1.md`.

files: harness-runs/task_plans/feat_test_fix_plan_on_driver/task_12_plan.md, harness-runs/task_plans/feat_test_fix_plan_on_driver/task_13_plan.md, harness-runs/task_plans/feat_test_fix_plan_on_driver/task_8_plan.md, harness-runs/task_plans/feat_test_fix_plan_on_driver/task_9_plan.md, harness-runs/task_plans/feat_test_fix_plan_on_driver/task_16_plan.md, harness-runs/task_plans/feat_test_fix_plan_on_driver/task_4_plan.md, harness-runs/story_plans/feat_test_fix_plan_on_driver_story_plan.md

## Task plan review

- **Must Fix 1 (`RunGatesRequest` fields break the whole-tree type check)** — applied. `task_12_plan.md`: the six fields are declared after `read_process_table`, each with the default the finding names. `run_gates_row` raises `ValueError` naming `plugin_dir` or `scratch` when either is unset, and a new `tests/test_run_gates_run.py` case covers that. `RunGatesOutcome.session_rows` is declared last with the default `()` for the same reason. Task 12 now states that it edits neither `engine_run.py` nor `test_run_gates_drive.py`. `task_13_plan.md` → `**Depends on:**` restates the same field types and defaults, and says Task 13 must pass all six.
- **Should Fix (`{j}` in `commit_fix_plan` / `route_fix_plan`)** — applied in `task_8_plan.md`: `j` is the number of the highest-numbered index the function reads, never `resolve_gate_round`'s.
- **Should Fix (Task 16 "both occurrences")** — applied in `task_16_plan.md`: one parenthesised occurrence, plus the bare `Phase G's gate round;`. Confirmed against the schema at line 376.
- **Should Fix (Top risks is five sentences)** — applied. It is now three sentences. `## Context` measures 494 words.
- **Should Fix (D6 missed lesson)** — applied: register row 83 is added, `no-change`, with the finding's reason.
- **Should Fix (scripted writer must write the index)** — applied in `task_12_plan.md`. Every scripted writer `returned` uses `fake_planning_agent.py`'s existing `writes` key, so the fake itself is not edited. The `fixable: 0` case writes `state/test_fix_plans/b_task_round_1.md` with a `## Not fixable on this branch` section and no entry.
- **Nice to Have (`DISPATCH_NEXT_STEP`)** — applied. Task 12 imports `host/run_exits.py` → `PAUSE_NEXT_STEP` / `BUDGET_NEXT_STEP` (`dispatch {nodes}…`) under the aliases `DISPATCH_NEXT_STEP` / `DISPATCH_BUDGET_NEXT_STEP`, and defines no new literal.

## Architecture review

- **Should Fix 1 (`_launch_reason`)** — applied. Task 12 moves the read into a module-level `host/run_exits.py` → `launch_reason(sessions, node)`. The method delegates to it, and `run_gates_run.py` imports it. `run_exits.py` is added to Task 12's `### Targets`. It is nested under the stops bullet, so Task 12 stays at 5 `Work:` bullets.
- **Should Fix 2 (`QUESTION_HEADING`)** — applied in `task_9_plan.md`. The heading is built with the imported constant, and `questions_park.md` holds only the surrounding text.
- **Should Fix 3 (doc-comment ordering, Tasks 2 / 16)** — rejected and recorded in the index's `## Rejected findings`. The configured layer order ships the catch-all `general` layer last, and the two files carry the same text, so the order does not matter.
- **Nice to Have (`gate_log_path` sanitizing)** — applied in `task_4_plan.md`: one private `_sanitized_branch` used by both functions.

## Scope register

The target set changed: Task 12 gains `host/run_exits.py`. That file is application source, not durable corpus text, so it owes no row. D1 was re-run verbatim, and its hits are still the files of rows 1–10. The plan edits changed nothing in the tree, so D2–D5 reach the same sites. Row 83 closes the D6 gap the review found.
