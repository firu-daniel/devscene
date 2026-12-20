# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_5_plan.md` does not name the existing owner of "put a path back to `HEAD`".** The Commit bullet asks the step to "put such a path back to its bytes at `HEAD`, or delete it when `HEAD` has none". `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `put_back` already does that, and refuses a path with a symbolic link in it. `.claude/context/conventions.md` → `### Where a new responsibility goes` says a responsibility with a home does not get a second one, and that the owner is imported.
   **Fix:** name `put_back` as the function the step calls. Its git calls do not pass `-c core.fsmonitor=false`, which `task_3_plan.md` requires of unsandboxed reads of the working copy, so have the task extend it for that rather than write a second restore. Confirmed by reading `docs_files.py`; no probe was run.

2. **`task_3_plan.md` puts a working-tree reader in the module that reads `HEAD`.** `uncommitted_changes` goes in `records/git_tracked.py`, whose docstring limits it to whether git tracks a path and what a path holds at `HEAD`. What differs in the worktree is the subject of `records/worktree_status.py`. The `records` layer is right; only the module is in question (`.claude/context/conventions.md` → `### Where a new responsibility goes`).
   **Fix:** place the function in `records/worktree_status.py`, or in its own `records` module, with its cases in the matching test file. Update the module path in `task_5_plan.md`.

3. **`task_6_plan.md` adds a narration prefix the layer's rule does not provide for.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants` gives two kinds of line: a row's, under its phase prefix, and the driver's own, under `DRIVE_NARRATION`. The story says the step is not a table row, yet the task narrates it under `[checks-drive] `. No wrong result was identified, so this does not gate.
   **Fix:** narrate under `DRIVE_NARRATION`, or keep the prefix as a `Final` beside it and record in the story that the conventions sentence needs a supervised update, as scope register row 16 does for the subject list.

## Nice to Have

1. **`task_6_plan.md`: the README's `## The layers` table.** The README bullet could also ask for the new `host/end_of_run_*` and `records/end_of_run_checks.py` modules to be reflected there.
2. **`task_5_plan.md`: the artifact kind's constant.** The task could say that `end-of-run-fixes` is a `Final` in `host/end_of_run_step.py`, as `.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires of a host module that commits a kind.
