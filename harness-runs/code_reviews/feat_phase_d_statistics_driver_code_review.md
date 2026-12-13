# Code Review: feat_phase_d_statistics_driver

## Context

Branch `feat_phase_d_statistics_driver`, reviewed 2026-12-14 against `origin/dev`: 56 changed files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 28 run-artifact files excluded from the reviewed diff. The branch does what the task prompt asks: Phase D has five ledger entries in the template, the flow host's copy and `hr_ledger_phases`; the driver writes, commits and pushes the statistics with `Ds` ticked and hands off at `Do`, or at `Dd` while the docs entry is open; a failed writer or a refused commit is logged and ticked, never parked; and the user-review engine keeps its single `R5`. There is no Must Fix. The two Should Fix findings are duplicated halt handling between two row runners and one unrecorded silent failure; the two Nice to Have findings are wording and a missing pointer. One suite was run for this review, `devscene-flow-host/tests/test_statistics_drive.py`, 9 of 9 passing; the full suites are the Run gates phase's. The other conclusions come from reading the code and its tests. The deterministic sweep exited 0 with no hits. The caller check over the new exported symbols found no un-wired feature. The prompt's record of the 2026-12-13 `fix_run_analytics_driver_time` run was checked against that run's committed artifacts. No per-unit review files exist, so nothing was carried over. Parity is off.

- `cli`, no finding: the new graph's `OUTER_LOOP_SCRIPTS` row and its verbatim-copy case, the watcher's mirrored entry list and its byte-for-byte test, the ledger phase set with one open-entry case per id, and the configuration description kept equal in the schema, the model and `docs/config.md` all came back clean.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 3** — Cite the statistics row's section in `docs/watcher.md` _(layer: general)_
2. [ ] **Finding 4** — Name the docs phase's endings as the ledger template does _(layer: plugin)_
3. [ ] **Finding 2** — Record an observation when the statistics writer reports a file it did not write _(layer: devscene-flow-host)_
4. [ ] **Finding 1** — Share the row runners' halt handling in `host/row_walk.py` _(layer: devscene-flow-host)_

## Should Fix

### 1. The statistics row copies the Run gates row's STOP / PAUSE handling, and imports its constants from that sibling runner
→ [finding_1.md](feat_phase_d_statistics_driver_code_review/finding_1.md)

### 2. A writer that returns `written` but writes no file leaves no observation
→ [finding_2.md](feat_phase_d_statistics_driver_code_review/finding_2.md)

## Nice to Have

### 3. `docs/watcher.md` cites every row's decision record except the new statistics row's
→ [finding_3.md](feat_phase_d_statistics_driver_code_review/finding_3.md)

### 4. The docs phase's list of endings leaves out a survey that finds nothing to write
→ [finding_4.md](feat_phase_d_statistics_driver_code_review/finding_4.md)
