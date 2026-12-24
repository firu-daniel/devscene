# Code Review: feat_refuse_launch_without_driver

## Context

**Branch:** `feat_refuse_launch_without_driver`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev` (51 files): the refused launch, its resume and its protection in `autonomous-watcher.sh` and `cleanup-merged-worktrees.sh`, the watcher suites moved to the stand-in driver, `doctor`'s message, the shipped READMEs, the three plugin commands and `AUTONOMOUS_FLOW.md`, the flow host README and `docs/`. 24 run-artifact files excluded from the reviewed diff.

The refusal, the resume of each kind of refused launch, the rejected drop, the cleanup sweep and the finished ledger behave as the task prompt asks, by reading the code and its tests; this review ran no suite. The new suite `cli/test/watcher-refused-launch.test.mjs` and the refusal cases of `cli/test/watcher-planning-driver.test.mjs` are present. The Pass 0 sweep script exited 0 with no hits, so none became findings. The branch adds no exported symbol without a caller. No per-unit review files exist, so nothing was carried over. What is left: one remedy in a GitHub job that does not clear its cause, one rationale clause in a command file, assertions that can no longer fail, and one inaccurate sentence.

- `devscene-flow-host`: no finding. Checked clean: the README describes the refusal as the watcher makes it, names functions that exist, and changes no source, dependency or import rule.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Drop the rationale clause from the refused-launch stop in `branch-user-review.md` _(layer: plugin)_
2. [x] **Finding 4** — Say that a refused launch that had not started begins from its beginning _(layer: cli, plugin)_
3. [ ] **Finding 3** — Point the "no refusal" assertions at the line the watcher now logs _(layer: cli)_
4. [ ] **Finding 1** — Name the default branch in a GitHub job's `phases.docs` remedy _(layer: cli, general)_

---

## Must Fix

### 1. In a GitHub job, the `phases.docs` remedy changes a branch the next run does not use
→ [finding_1.md](feat_refuse_launch_without_driver_code_review/finding_1.md)

### 2. `branch-user-review.md` gains a rationale clause its reader does not act on
→ [finding_2.md](feat_refuse_launch_without_driver_code_review/finding_2.md)

---

## Should Fix

### 3. Fourteen assertions look for a log line the watcher no longer writes, so they cannot fail
→ [finding_3.md](feat_refuse_launch_without_driver_code_review/finding_3.md)

### 4. Two texts say a refused launch always continues where the run stood
→ [finding_4.md](feat_refuse_launch_without_driver_code_review/finding_4.md)
