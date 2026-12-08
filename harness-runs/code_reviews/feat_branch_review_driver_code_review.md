# Code Review: feat_branch_review_driver

## Context

**Branch:** `feat_branch_review_driver`
**Date:** 2026-12-08
**Reviewed:** the whole branch diff against `origin/dev`, 57 files. That covers:
- the new `task_branch_review` graph and its `OUTER_LOOP_SCRIPTS` row, the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror and its test (`cli`);
- the Phase B and C driver-path notes, the `Bg` / `Bm` tick order and the absent `per_task_findings_root` (`plugin`);
- `records/git_tracked.py`, `records/review_park.py`, `host/stale_review.py`, the `MetaReview` / `ReviewAnswers` / `ReviewMemory` machinery, the question park, `CODE_REVIEW_ROW`, `BRANCH_REVIEW_PHASE` and their suites (`devscene-flow-host`);
- the schema, `docs/config.md`, `docs/development.md`, `package.json`, `docs/flow-graph-walker.md` and `docs/watcher.md` (`general`).

36 run-artifact files excluded from the reviewed diff.

**Accompanying items.** Every item `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` requires for a new flow graph and a new engine row is present:
- the `CORE_FOR_FLOW` row, the `_FUNCTION_TABLES` entry and the `test_core_agreement.py` load;
- the `PHASE_TABLES` row, with the runner derived from `LOOP_ROWS`;
- an `error` / `landed_wrong` edge to `<ask>` resuming at itself on every new function node.

The graph is also added to `validate:graphscene-schema` and to `cli/test/outer-loop-scripts.test.mjs` → `WALKER_FILES`. Each new test file opens with its rule header. Whether the tests pass is for the Run gates phase to establish: this review ran no suite.

**Pass 0.** The sweep, `review-sweep.sh`, exited `0` with 0 hits, so no finding came from it. The new-exported-symbol caller check covered about forty new public names under `devscene-flow-host/src`. Each has a caller outside its defining file, so there is no dead symbol.

**Inputs that produced no leads.** The planning rounds' `## Incidental findings (not gating)` sections gave none: `task_plan_reviews/` and `architecture_reviews/` carry none, and the parity and user-review folders do not exist. No task file records an `**Assumption:** ` line.

**Pass 2.** `per_task_findings_root` (`harness-runs/task_plan_point_reviews/feat_branch_review_driver_task_plan/`) does not exist, so Pass 2 was a no-op.

**Parity.** `phases.parity` is `false`, so no parity cross-check was made.

**Result.** The driver's literals agree with `plugin/instructions/plan_orchestration_instructions_core.md` and `plugin/agents/branch-reviewer.md`, and so does its route. That covers commit-then-park with no tick, the `Review park:` line and `Phase B review questions` origin, the `Park answer:` answer form, the pending test against the committed index, the `Bg`-then-`Bm` tick order and the stale untracked-index removal. What is left is three documentation and docstring findings.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 3** — Drop the plan task numbers from the `records/review_park.py` docstring _(layer: devscene-flow-host)_
2. [x] **Finding 2** — Drop the stale count from the flow host README's **Check 14.** sentence _(layer: devscene-flow-host)_
3. [x] **Finding 1** — Cite `host/loop_prompts.py` → `LoopPromptBuilder`, not `host/reviewers.py`, for the meta-review file index _(layer: general)_

---

## Must Fix

_None._

---

## Should Fix

### 1. The walker document cites `host/reviewers.py` as what numbers the Phase B meta-review files, but no code there does
→ [finding_1.md](feat_branch_review_driver_code_review/finding_1.md)

### 2. **Check 14.** in the flow host README says "the four commit functions" but lists seven
→ [finding_2.md](feat_branch_review_driver_code_review/finding_2.md)

---

## Nice to Have

### 3. The `records/review_park.py` docstring points at this branch's plan task numbers
→ [finding_3.md](feat_branch_review_driver_code_review/finding_3.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false` in `devscene.config.json`, so there is no reference implementation to diverge from and this section is empty.
