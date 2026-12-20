# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_5_plan.md` does not name the existing owner of "put a path back to `HEAD`".** The Commit bullet asks the step to "put such a path back to its bytes at `HEAD`, or delete it when `HEAD` has none". `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `put_back` already does that: it unstages the path, restores its bytes and executable bit, deletes a path `HEAD` lacks, and refuses a symbolic link. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility with a home does not get a second one, and that the owner is imported.
   **Fix:** name `put_back` as the function the step calls. If it cannot be used, say why in the task: it runs `git reset` without `-c core.fsmonitor=false`, which the story's rule for unsandboxed reads of the working copy would not allow. In that case, have the task extend `put_back` rather than write a second restore. Confirmed by reading both files; no probe was run.

2. **`task_3_plan.md` puts a working-tree reader in the module that reads `HEAD`.** `uncommitted_changes` goes in `records/git_tracked.py`, whose docstring limits it to whether git tracks a path and what a path holds at `HEAD`. What differs in the working tree is `records/worktree_status.py`'s subject (`modified_tracked_paths`), and `records/test_fix_plans.py` cites it as the owner of that question. The layer is right; the module is not (`.claude/context/conventions.md` → `### Where a new responsibility goes`).
   **Fix:** place the function in `records/worktree_status.py`, or in its own `records` module, with its cases in the matching test file. Update the module path Task 5 cites.

3. **`task_6_plan.md` adds a narration prefix the layer's rule does not provide for.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` gives two kinds of line: a row's, under its phase prefix, and the driver's own, under `DRIVE_NARRATION`. The story says the step is not a table row, so its lines are the driver's own, yet the task narrates them under `[checks-drive] `. No reader of the prefix was found in `cli/`, `plugin/`, `scripts/` or `devscene-run-report/`, so nothing breaks.
   **Fix:** narrate under `DRIVE_NARRATION`, or keep the prefix as a `Final` beside `DRIVE_NARRATION` and record in the story that the conventions sentence needs a supervised update, as scope register row 16 does for the subject list.

## Nice to Have

1. **`task_6_plan.md`: the README's `## The layers` table.** Its `host` and `records` rows list each module's names. The README bullet could also ask for the new `host/end_of_run_*` and `records/end_of_run_checks.py` names there.
2. **`task_5_plan.md`: the artifact kind's constant.** The task could say that `end-of-run-fixes` is a `Final` in `host/end_of_run_step.py`, as `.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires of a host module that commits a kind.
