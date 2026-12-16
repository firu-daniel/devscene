# Skeptic Review: feat_done_summary_driver

## Context

**Branch:** `feat_done_summary_driver`. **Date:** 2026-12-16. **Reviewed:** the whole-branch diff against `origin/dev`, 52 project files, by segment:
- the `devscene-flow-host` run-complete row: `completion_check.py`, `summary_script.py`, `run_complete_step.py`, `run_complete_run.py`, `run_complete_park.py` and its template, and the `engine_run.py` / `phases.py` / `commit_points.py` / `entry_ticks.py` / `call_failures.py` edits;
- the observations put-back (`observations.py`, `observations_step.py`);
- the `cli` graph `task_run_complete.graph.json`, the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES`, its `done` hand-off and `classify_run_exit`;
- `devscene-run-report`'s outcome leaving out `D`;
- the `plugin` and `general` prose.

40 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/feat_done_summary_driver_code_review.md`, whose finding 1 covers the run-summary leftover riding the tick commit, and `harness-runs/architecture_branch_reviews/feat_done_summary_driver_arch_review.md`, which has no findings. No parity review ran: `phases.parity` is `false`. The branch records no `**Assumption:**` line, and the planning rounds record no incidental findings.

**Checks run:**
- **Check 1.** Every new function has a caller:
  - `run_run_complete_row` is called through `_ROW_RUNNERS`;
  - `incomplete_park` through `function_failure_park`;
  - `Observations.put_back` from `finish` and `ObservationsFunctions._not_committed`;
  - `RUN_COMPLETE_ENTRY` from the watcher mirror and the run-report outcome.
- **Check 3.** `completion_check.py` was compared with `autonomous_pause_and_ledger.md` → `### 1.8`'s predicate, and they match.
- **Wrapper call.** The `--artifact run-summary --flip D --push` call was checked against `commit-on-branch.sh`: the call is accepted, the `run-summary` path set is right, and an already-`[x]` `D` re-run gives exit 3.
- **Hand-off.** The driver hands off `done` and the watcher then launches no engine session; `hr_run_ledger_state` reads the finished ledger.
- **Resume.** Each resume point was traced: a saved `Call` at `commit` or `tick`, and a park at `check`.

**Headline:** the row is wired and behaves as the task prompt decides. There is one net-new Should Fix: the observations put-back's stated reason, in a docstring and in the decision record, is false.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Replace the false "later commits are built from the index" reason for the observations put-back with the `refresh-branch.sh` reason _(layer: devscene-flow-host, general)_

## Should Fix

### 1. The observations put-back's stated reason says later drive commits are built from the copy's index; the wrapper builds every commit from a temporary index seeded from the tip
→ [finding_1.md](feat_done_summary_driver_skeptic_review/finding_1.md)

## Intentional divergences (call-outs, not fixes)

`phases.parity` is `false`, so no divergence from a reference implementation was graded. The branch marks no other divergence as intentional.
