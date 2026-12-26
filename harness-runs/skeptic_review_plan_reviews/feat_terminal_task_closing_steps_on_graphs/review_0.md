# Review plan meta-review — iteration 0

## Should Fix
1. **The fix changes what `create-worktree.sh` does and leaves its reference row unchanged** — refers to review finding #1. File: `finding_1.md`.
   The `create-worktree.sh` row of the script table in `docs/watcher.md` ("Creates the clone a run executes in") lists what each mode does. After the fix, default mode also removes the branch's `observations.json`, and none of the five steps adds that to the row.
   **Fix:** in `finding_1.md`, add a step that puts one sentence in that row: a new branch's cut also removes the observations record an earlier run of the same name left beside the run logs.

2. **The Context gives no result for the `devscene-run-report` layer** — refers to "Structure". File: the index.
   The diff touches `devscene-run-report/` (`commands/run_summary.py`, `render/run_summary.py`), but the `**Reviewed:**` line does not name that layer. Reading its diff here showed docstring changes and `TASK_RUN_HEADING` moved to `devscene_flow_host.records.run_reports`, which that layer's import boundary allows. No missed defect was found, so this is not a Must Fix.
   **Fix:** in the index's Context, name the layer and say what was checked in it.

## Nice to Have
1. **The case the fix leaves to the user could be stated more plainly** — refers to review finding #1. File: `finding_1.md`.
   For a branch cut by hand, the finding's failure still occurs unless the user runs the documented `rm`. The finding says "document the one case no script sees", but not that the failure remains there.
   **Fix:** say so in one sentence under `**Fix:**`.

## Confirmation not executed
Finding 1 was confirmed by reading `_observations_target`, `Observations.start`, `create-worktree.sh`, and the watcher's own removal of the record with its test. The review's probe was read but not re-run, because the tool layer refused the command.
