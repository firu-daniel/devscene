# Skeptic Review: feat_refuse_launch_without_driver

## Context

**Branch:** `feat_refuse_launch_without_driver`
**Date:** 2026-12-24
**Reviewed:** the whole branch diff against `origin/dev` (51 files), adversarially: the refusal, its resume and the finished-ledger exit in `autonomous-watcher.sh`, with every caller of `spawn_engine`; the cleanup sweep; `doctor`'s message; the three plugin commands; the READMEs and `docs/`; and the suites that cover them. 30 run-artifact files excluded from the reviewed diff.

De-duplicated against the committed code review (four findings, all fixed) and the architecture review (no finding). The parity phase is off, so no parity review exists. Every new function in the watcher has a caller, and the refusal reaches the local, resumed and job launches. Three problems are left. The new "nothing left to do" exit also takes a ledger with `E` alone open, and such a run then pauses on every resume without ever starting its driver. The same exit takes a ledger that an earlier run of the same branch name left, so a new task is reported `completed`, or paused for good, with nothing done. And `docs/watcher.md` promises a `failed` record for an unreadable main configuration, which no whole pass produces. All three were reproduced with scratch probes on the watcher test fixture and its stand-in driver; no suite was run.

**The `plugin` layer has no finding.** `branch-resume.md`, `branch-status.md`, `branch-user-review.md` and `plugin/docs/AUTONOMOUS_FLOW.md` were read against `.claude/context/plugin.md` → `## Frontmatter`, `## Writing agent prose` and `## Citation`, and their changed text holds to those rules. The three commands test a refused launch on the same two fields as `record_launch_refused`, `status` and `launch_refused`.

**The `devscene-flow-host` layer has no finding.** Only its `README.md` changed, in three places. They were read against `.claude/context/devscene-flow-host.md` → `## What this layer is, and what it is not` and `## Records, and which one is the truth`. The two watcher functions the README now cites exist, and what it says of a refused launch matches them.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Say what an unreadable main configuration really does, and the remedy for each case _(layer: general)_
2. [x] **Finding 1** — Skip the driver only over a ledger the classification reads as finished _(layer: cli, general)_
3. [ ] **Finding 3** — Refuse a new task over an earlier run's ledger, and any task over a user-review ledger _(layer: cli, general)_

---

## Must Fix

### 1. A task ledger with `E` its one open entry is taken for "nothing left to do", so the run pauses on every resume and never starts its driver
→ [finding_1.md](feat_refuse_launch_without_driver_skeptic_review/finding_1.md)

### 3. A new task over an earlier run's ledger does nothing, and is reported `completed` or paused for good
→ [finding_3.md](feat_refuse_launch_without_driver_skeptic_review/finding_3.md)

---

## Should Fix

### 2. `docs/watcher.md` says an unreadable main configuration fails the launch, but the run is left as it was
→ [finding_2.md](feat_refuse_launch_without_driver_skeptic_review/finding_2.md)
