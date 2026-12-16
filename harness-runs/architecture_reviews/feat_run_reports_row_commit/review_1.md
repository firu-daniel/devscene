# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **Story index `feat_run_reports_row_commit_story_plan.md` and `task_2_plan.md`: "an earlier refused commit left the record dirty" holds only for an untracked record.** This is outside the architecture lens (behaviour, not layering), so it is non-blocking and recorded for a human. `devscene-flow-host/src/devscene_flow_host/host/run_reports.py` → `commit_run_reports` / `_not_committed` / `_put_back_committed` puts a refused record back to its bytes at `HEAD` whenever `HEAD` already holds it (*"after the record goes back to its bytes at `HEAD` … an untracked record stays"*). Once an earlier row's commit has landed, a later refused row commit therefore returns the record to `HEAD`. The drive-end commit then finds nothing to commit, and that row's reports are gone from the worktree. This is consistent with the goal "loses at most one row's reports". It contradicts the index's constraint text (*"even when an earlier refused commit left the record dirty. The drive-end commit keeps comparing against `HEAD`, so it picks that dirty record up"*) and Task 2's matching story-wide fact, which together imply that the drive end recovers a refused row's reports in every case. Task 5's refused cases (a) and (b) both refuse while the record is still untracked, so neither case exercises the tracked put-back path. Confirmed by reading `host/run_reports.py`; no probe was run.

## Nice to Have

1. **`task_2_plan.md`: `held_run_reports` reads the record's raw bytes in `host`.** `.claude/context/devscene-flow-host.md` → `## The internal layers` assigns *"Reading a record into a value"* to `records`. A raw-bytes snapshot used only by a `host` commit rule matches the module's existing precedent: `record_report` and `commit_run_reports` both call `path.read_bytes()` in `host/run_reports.py`, and `records/run_reports.py` → `run_reports_path` still owns the path. So the placement is not a violation. If a second consumer ever needs the snapshot, it should move to `records/run_reports.py` beside `run_reports_path`.
