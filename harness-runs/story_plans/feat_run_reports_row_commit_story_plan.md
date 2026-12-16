# Story: Commit the run reports record at the end of every row that records a report

## Context

Today `devscene-run-driver` commits the run reports record (`<state_dir>/run_summaries/<branch>_reports.json`) only once, at drive end, after the observations. A drive that runs from planning through the skeptic review therefore keeps every report the plan writer, `branch-reviewer` and `skeptic-reviewer` returned uncommitted until it ends. A refused commit, a stall reset or a cancelled job then loses all of them. This branch keeps the drive-end commit and adds a commit at the end of every row the drive runs, setup and table rows alike, that changed the record. After this change a failure loses at most one row's reports.

Constraints that bind every task:

- **Only the driver's record changes.** The engine session's per-report commit (`devscene-run-reports` plus `--artifact run-reports`) is not touched (task prompt, *Decided*). The Done summary row is not this branch's work.
- **The trigger is "the row changed the record", not "the record differs from `HEAD`".** A row that leaves the record's bytes as they were before it ran makes no record commit, even when an earlier refused commit left the record dirty. The drive-end commit keeps comparing against `HEAD`, so it picks that dirty record up.
- **A refused row commit never stops the drive and never parks.** It is one narrated `run-reports: not committed — …` line, the existing `commit_run_reports` behaviour. The next row runs as the outcome says. The run summary README already calls these commits best-effort and never a gate. The *Done when* clause holds over the ledger's park-on-failed-commit rule, which covers flow commit points rather than this record.
- **All the work is in code, docstrings, comments and tests.** No durable corpus text changes, so no scope register is owed. The wrapper comment that describes the driver's timing is a shell-script comment. It lives in two byte-identical copies, which ship in configured layer order: the `cli` template first and the self-adopted `scripts/` copy last, under the catch-all layer.
- Every task's commit leaves passing every existing test its change affects: the task that changes the drive's commit order updates every expectation that change falsifies.

**Top risks:** The likeliest failure is a record commit after a row that changed nothing, turning one commit into one per row or retrying a refused record after every later row; Task 2's before/after rule guards it, and Task 5 proves it on a real drive. The second is a refused row commit that faults the drive or skips the next row, which Task 3 guards by narrating the line and carrying on, and Tasks 4 and 5 prove. The third is an existing suite left pinning the old drive-end commit order, which Task 3 guards by updating every such expectation in its own commit.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, while a run is iterating this index. `[ ]` markers anywhere else, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_run_reports_row_commit/task_<K>_plan.md`. Entries follow the configured layer order, with the catch-all layer last.

1. [x] **Task 1** — Correct the commit wrapper template's account of when the run driver commits the run reports record _(layer: cli)_ _(points: 5)_
2. [x] **Task 2** — Add `held_run_reports` and `commit_row_reports`, committing the record only when a row changed it _(layer: devscene-flow-host)_ _(points: 10)_
3. [ ] **Task 3** — Commit the run reports record after every row `run_engine` runs _(layer: devscene-flow-host)_ _(points: 20)_
4. [ ] **Task 4** — Prove `run_engine`'s row bracket in the engine suite _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Prove the row commit end to end in a new run reports row-commit suite _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Mirror Task 1's wrapper comment into the self-adopted `scripts/commit-on-branch.sh` _(layer: general)_ _(points: 5)_
