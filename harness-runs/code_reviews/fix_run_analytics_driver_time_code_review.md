# Code Review: fix_run_analytics_driver_time

## Context

**Branch:** `fix_run_analytics_driver_time`
**Date:** 2026-12-13
**Reviewed:** the whole branch diff against `origin/dev`, 16 files: the watcher's work-interval recording, `run-analytics.sh` and its two `jq` programs, two state-directory READMEs, eight test suites, `docs/watcher.md` and `plugin/commands/branch-status.md`. 17 run-artifact files excluded from the reviewed diff.

Every "Done when" point of the task prompt is implemented, and each has a test on the branch except the digest's wording, which was checked by reading. This review ran no test suite, so whether the tests pass is for the Run gates phase to establish. One Should Fix: two tables in `docs/watcher.md` omit the new file.

**Probe on the reported run.** `bash scripts/scratch-run.sh harness-runs/scratch/branch_review_probe.mjs` rolled up the committed record of `feat_test_fix_loop_driver` with this branch's `run-analytics-report.jq`. The slowest sub-agent changed from the statistics writer (37 866 ms) to `18-implement` (580 636 ms, 9m40s). That record holds no work intervals, so its wall time stayed at 4 324 388 ms with `no_session_ms` 0, as documented. With one assumed interval over the whole run, the wall time equalled the run's span (9 430 981 ms), and active, idle and no-session time added up to it.

**Pass 0 sweep.** 0 hits. The sweep document was read from `origin/dev`, because this run copy has no local `dev`. No new exported symbol under `cli/src`; the new shell function `record_work_event` has four call sites, and the new `jq` mode `work_intervals` is called by `run-analytics.sh`.

**Incidental findings.** The task-plan and architecture review folders hold none. The first lookup over all five folders was refused by the permission layer; those two were then read on their own. The other three were not read: they belong to the parity phase, which is off, and to the user-review flow, which has not run.

**Per-unit reviews.** The per-unit findings folder does not exist, so nothing was carried over.

**Layers with no finding:**

- `cli`: shell-asset rules, the one-producer and module-header rules, the jq 1.5 floor (by reading), template placement, best-effort error handling, the test header and fixture rules, and tree-guard registration (no new tree-reading test) came back clean.
- `plugin`: frontmatter, citation form, field names against the producer's header, placeholder vocabulary and the single-owner rule came back clean.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Add the work-intervals file to the watcher document's output table _(layer: general)_

---

## Should Fix

### 1. Add the work-intervals file to the watcher document's output table
→ [finding_1.md](fix_run_analytics_driver_time_code_review/finding_1.md)
