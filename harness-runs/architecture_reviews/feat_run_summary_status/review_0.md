# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_1_plan.md` and `task_2_plan.md` each compose the run-summary path inline, a third and fourth shell copy, and the plans never say they looked for an existing one** — `.claude/context/conventions.md` → `### Where a new responsibility goes`, **Before adding a copy of anything, grep for it.**
   `<state_rel>/run_summaries/<branch>.md` is already composed inline in `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_stage_set` (`UCL_PATHS=("$s/run_summaries/$branch.md")`). Task 1 adds another copy in `autonomous-watcher.sh` → `classify_run_exit` ("`run summary on the branch: <state_rel>/run_summaries/<branch>.md`"), and Task 2 adds one in `remote-run.sh` → `verb_deliver` ("`<path>` is `<state_rel>/run_summaries/<branch>.md`"). All copies give the same path today, so no step fails and this is not a Must Fix. Still, the plans should either name the existing copy and say why one more inline copy is acceptable, or have Task 1 add a single path helper to `cli/templates/scripts/lib/harness-run-lib.sh` that both scripts call. If the helper is added, Task 2's `### Targets` and Task 1's diff-scope Verification bullet both need to list the library.

## Nice to Have

1. **`task_3_plan.md` and `task_2_plan.md` each define the outcome-line selection themselves.** Both use "the first line beginning `**Outcome:** ` after `## Task run`, before the next `## `" against the producer's `TASK_RUN_HEADING` (`devscene-run-report/src/devscene_run_report/render/run_summary.py`). The shell and the prose cannot share code, but Task 4's docs could state the selection rule once and cite it from both surfaces, so the next change to the summary's shape has one description to update.
