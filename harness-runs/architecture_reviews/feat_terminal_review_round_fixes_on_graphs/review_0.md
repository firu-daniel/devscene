# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix
1. **`task_1_plan.md` — the test for "is this path a review file" has no named owner in `records`.** The task has `TaskFiles` treat as the user's *"every review file of the branch, of any round, present or deleted"*. The names of those files belong to `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py` (`REVIEWS_DIRECTORY`, the private `_ROUND_SUFFIX`, `review_files`). `review_files` lists only what is on disk, so it cannot answer for a deleted file, and `### Targets` does not name that module. An implementer who keeps to the targets may write a second copy of the name pattern in `host/task_files.py`. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` puts a record's file-name literals in the module that reads the record, with other modules importing them from there; `## The internal layers` puts reading a record's shape in `records`.
   **Fix:** add `records/review_rounds.py` and its suite to Task 1's targets, with one function there that answers whether a repo-relative path names a review file of the branch, whether or not it exists. `TaskFiles` calls that function.
