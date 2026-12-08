# Code Review: feat_skeptic_review_driver

## Context

**Branch:** `feat_skeptic_review_driver`
**Date:** 2026-12-08
**Reviewed:** the whole branch diff against `origin/dev`, 40 files. That covers:
- the new `task_skeptic_review` graph and its `OUTER_LOOP_SCRIPTS` row;
- the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror and its test;
- `SKEPTIC_REVIEW_ENTRIES`, `SKEPTIC_REVIEW_ROW` and `SKEPTIC_REVIEW_PHASE`;
- the one verdicts-aware writer reader (`EntryLoopExecutor._verdict`);
- `_held`'s generating-entry gate and the stale-index removal before `answer`;
- the core-agreement, review-literal and end-to-end drive suites;
- the core's and override G's Phase C2 prose, `AUTONOMOUS_FLOW.md`, the `devscene-flow-host` README, `docs/flow-graph-walker.md`, `docs/watcher.md`, `docs/config.md`, the schema description and `validate:graphscene-schema`.

31 run-artifact files excluded from the reviewed diff.

Every accompaniment `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires for a new flow graph and a new engine row is present:
- `CORE_FOR_FLOW`, `LOOP_FLOWS`, `PROMPT_SOURCE_DOCUMENTS` and `_FUNCTION_TABLES` rows;
- the `PHASE_TABLES` row;
- the graph listed in `validate:graphscene-schema` and in `cli/test/outer-loop-scripts.test.mjs` → `WALKER_FILES`.

Every new test file opens with its rule. This review ran no suite. Whether the suites pass is for the Run gates phase to establish.

**Pass 0:**
- `review-sweep.sh` exited `0`: no hits, so nothing became a finding.
- Caller check: all five new exported symbols have callers outside their defining files across every layer path. These are `PASS_QUESTIONS_OUTCOME`, `SKEPTIC_REVIEW_FLOW`, `SKEPTIC_REVIEW_ROW`, `SKEPTIC_REVIEW_PHASE` and `SKEPTIC_REVIEW_ENTRIES`.

**Other checks:**
- No `**Assumption:**` line exists under `harness-runs/task_plans/feat_skeptic_review_driver/`.
- `per_task_findings_root` (`harness-runs/task_plan_point_reviews/feat_skeptic_review_driver_task_plan/`) does not exist, so Pass 2 had nothing to reconcile.
- The planning rounds left one incidental lead: the producer-stand-in lesson on Task 6's `index_path` read. The drive suite's fake `FAIL` returns carry `index_path` and `must_fix_count`, so the lead does not hold.
- `phases.parity` is `false`, so no parity cross-check runs.

The one finding below is what is left.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Read a skeptic `PASS` over the committed index the same way at `generate` as at `answer` _(layer: plugin, devscene-flow-host, general)_

---

## Must Fix

---

## Should Fix

### 1. A skeptic `PASS` at `generate` over the committed index escalates, though the same `PASS` at `answer` goes on to the meta-review
→ [finding_1.md](feat_skeptic_review_driver_code_review/finding_1.md)

---

## Nice to Have

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
