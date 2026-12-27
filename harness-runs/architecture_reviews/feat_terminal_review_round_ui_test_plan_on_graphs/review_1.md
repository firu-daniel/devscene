# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **The new question has no stated writer** — `task_2_plan.md`. Rule source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"A responsibility that already has a home does not get a second one."*).
   `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_exits.py` owns this row's parks: `_Parks._park` opens the body with `UI_TEST_PLAN_PARK_LINE`, passes it through `machine_path_cleaner` and writes it with `write_park`. Its docstring says never `park_once`, because an earlier round's unanswered question would swallow this round's. Task 2 adds a park for `UsersFilesInTheWay`, but neither names that module nor lists it under `### Targets`. The nearest example, `host/fix_plan_run.py` → `_ask_about`, uses `park_once`, so copying it would break the rule of this row. Add `ui_test_plan_exits.py` to the targets and have the question written there, through the same `_park`.
2. **The README's module list does not gain the new name** — `task_12_plan.md`. `devscene-flow-host/README.md` → `## The layers` lists the names of `host/open_ui_test_update.py`, among them `plan_changes` and `unfinished_update_paths`. Task 1 adds `users_plan_changes` there, and no **Work** bullet of Task 12 updates the row. Add one.
