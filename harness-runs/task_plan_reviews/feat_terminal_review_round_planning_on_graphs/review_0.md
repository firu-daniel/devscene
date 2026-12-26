# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — the shared list of the writer's files needs an edit no task is assigned**
   Task 2 asks that `writer_files(…)` and `restore_writer_files` read "one shared list, so that the two cannot differ". Today `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py` → `restore_writer_files` works its paths out inline (the plan index, its folder, the `fix_plan_<N>_*` names found on disk and in `HEAD`, and `LESSONS_PATH`) and exposes no list. Sharing it means editing that file. Task 2's `### Targets` names only `host/fix_plan_files.py` and its test. Task 5 does edit `fix_plan_dispatch.py`, but its file only consumes `writer_files(…)` and never says that the restore must use it. The match matters: a path the restore puts back and `writer_files` does not name is a user's edit discarded without the question.
   **Raised against:** "`writer_files(…)` names the files `host/fix_plan_dispatch.py` → `restore_writer_files` puts back, from one shared list, so that the two cannot differ."
   **Must hold:** exactly one task is assigned the change that makes `restore_writer_files` and `writer_files(…)` take their paths from one list, that task's `### Targets` names every file the change edits, and the other task's file states the same contract.
   **Class:** Wrong build
   **Failure:** If the implementer does Task 2's second Work bullet within its `### Targets`, then `restore_writer_files` keeps its own inline list beside `writer_files(…)`, Task 5's file does not ask for the change either, and the two lists the plan requires to be one stay separate.
   **Fix:** In `task_2_plan.md`, add `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py` to `### Targets` and say in the second Work bullet that `restore_writer_files` takes its paths from the shared list, its behaviour unchanged. Name the module that holds the list so that no import cycle results. Add a Verification bullet that compares the paths the restore puts back with `writer_files(…)` for round 1 and round 2. In `task_5_plan.md`, restate under **Depends on:** that the restore already reads that list. Alternatively, move the whole shared-list change into Task 5, whose `### Targets` already names the file, and drop the claim from Task 2.

## Should Fix
- **`task_6_plan.md` — the new park template is missing from `### Targets`.** The third Work bullet creates "a new template in `fix_plan_templates/`", but `### Targets` lists only `host/fix_plan_run.py` and the test. Add the file under `devscene-flow-host/src/devscene_flow_host/host/fix_plan_templates/` with its name.
- **`task_8_plan.md` — say that `end_call`'s engine has a default.** "`end_call` takes the engine", while its caller `commands/terminal_run.py` is changed only in Task 9. The Verification bullet that the existing cases pass unchanged implies a default of the task engine; state it, so that a typed task run keeps working at Task 8's own commit.

## Nice to Have
- **Story index, `## Scope register`** — most rows group several sites in one `Site` cell. One row per site would make each disposition checkable on its own. Every site the three commands reach does appear in a row.
