# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_1_plan.md` and `task_2_plan.md` — which round a review-file path belongs to has no named owner in `records`.** Task 1 has `TaskFiles` treat as the user's *"every review file of the branch, of any round, present or deleted"*. Task 2 has `require_screened_fixes` judge *"a review file of round `number` or an earlier one"* and pass one of a later round. Both need to go from a path to its round. That name pattern belongs to `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py`, where it is private (`_ROUND_SUFFIX`, `_numbered_files`). The public `review_files` returns only paths that are on disk, with no round number, so it cannot answer for a deleted file. Neither task's `### Targets` names that module, so an implementer who keeps to the targets may write a second copy of the pattern in `host/task_files.py`. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` puts a record's file-name literals in the module that reads the record, with other modules importing them from there; `## The internal layers` puts reading a record's shape in `records`.
   **Fix:** add `records/review_rounds.py` and its suite to Task 1's targets, with one function there that answers which round of the branch a repo-relative path names, or none, whether or not the file exists. `TaskFiles` calls it, and Task 2's `require_screened_fixes` can use the same function.
