### 3. `docs/watcher.md` leaves the push before the summary out of `push-branch.sh`'s callers

**File:** `docs/watcher.md` (the `push-branch.sh` row of the script table) — "at each `push_branch` node, at a row's publish of landed commits, and at each check for a held push when the unpushed commits change a workflow file"

The row lists every point where the run driver calls `push-branch.sh`. This branch adds one: `push_waiting_commits` (`devscene-flow-host/src/devscene_flow_host/host/push_points.py`) pushes before the run summary is written, from `host/run_complete_step.py` and `host/catalog_summary.py`. It is none of the three points listed. An operator who uses the row to trace a push made at the end of a run concludes that the driver makes none there. The round-0 plan review raised the same gap, and it was not carried into Task 11.

**Fix:** in that row, replace

```
at each `push_branch` node, at a row's publish of landed commits, and at each check for a held push when the unpushed commits change a workflow file
```

with

```
at each `push_branch` node, at a row's publish of landed commits, before it writes the run summary when commits wait to be pushed, and at each check for a held push when the unpushed commits change a workflow file
```

Change nothing else in the row.

**Verification:** `grep -c "before it writes the run summary when commits wait to be pushed" docs/watcher.md` prints `1`.
