# Test Fix Plan: fix_planning_driver_park_handoff — task round 1

## Context

**Branch:** `fix_planning_driver_park_handoff`
**Test log:** `harness-runs/test_run_logs/fix_planning_driver_park_handoff/task_round_1.log`
**Earlier logs:** none (first round).
**Summary:** The typecheck gate passed (`exited 0`). The test gate exited 1 because exactly one of its 31 sub-gates failed: gate 6a, `no machine paths`. Four tracked research briefs under `docs/` spell an absolute working-copy path under the home directory.

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the fix loop.** The loop walks the `[ ]` entries below from top to bottom, and the commit step flips each one to `[x]` when its fix's commit lands. Any `[ ]` marker elsewhere, such as the sub-step bullets inside a per-finding file, is informational only. It is never the iteration source, and the commit step does not touch it.

Each entry resolves to a self-contained `finding_<K>.md` under `harness-runs/test_fix_plans/fix_planning_driver_park_handoff_task_round_1/` through its `**Finding K**` reference. The entries are ordered lowest blast-radius first.

1. [x] **Finding 1** — Rewrite the absolute working-copy paths in the four research briefs under `docs/` so that gate 6a prints nothing. _(layer: general)_

---

## Must Fix

### 1. Four research briefs name an absolute working-copy path under the home directory
→ [finding_1.md](fix_planning_driver_park_handoff_task_round_1/finding_1.md)

---

## Not fixable on this branch

None.

---

## Source failures

- **Gate `typecheck` (`commands.typecheck`)**: passed (`== run-test-suite.sh: gate typecheck exited 0 ==`). There are no failures in this section.
- **Gate `test` (`commands.test`)**: failed (`== run-test-suite.sh: gate test exited 1 ==`; `run-gates: 1 failed, 30 passed`).
  - `6a no machine paths`: maps to **Finding 1**. Round class: first round, with no earlier log to classify against. Its four printed hits are `docs/scene-integration-layer-research/_review_brief.md:3`, `docs/scene-integration-layer-research/_brief.md:5`, `docs/ai-demand-research/_review_brief.md:3` and `docs/ai-demand-research/_brief.md:5`.

The log also reports two legs as `SKIPPED`: `13d Python container tests` (not opted in) and `14d zizmor over the rendered workflows` (zizmor 1.30.1 unavailable). It also lists the gates the script cannot run. None of these counts as a failure, and none yields a finding.
