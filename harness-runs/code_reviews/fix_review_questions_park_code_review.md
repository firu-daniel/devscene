# Code Review: fix_review_questions_park

## Context

**Branch:** `fix_review_questions_park`
**Date:** 2026-12-08
**Reviewed:** the whole branch diff against `origin/dev`, 14 files. The diff covers:
- both reviewers' question shape and their **Re-dispatch with answers.** contract (Task 1);
- the core's new `## Review questions — every one parks` section, with its B.1 / C2.1 / D.2 / `## Stop conditions` edits (Task 2);
- the `<ask>` bindings and the widened `<park_answer_lookup>` in both orchestration forks, plus the `Bg` / `C2g` / `C2m` / `C2f` flip rules (Task 3);
- the planning fork's Override 2(a) carve-out and its consume-then-archive bullet (Task 4);
- `mode_contract.md`, `autonomous_pause_and_ledger.md` §1.3, `AUTONOMOUS_FLOW.md` and the semi-autonomous command summary (Task 5);
- `cli/test/review-questions-park.test.mjs`, and the one-line follow-on in `cli/test/run-gates-park-answer.test.mjs` (Task 6).

20 run-artifact files excluded from the reviewed diff.

Headline conclusions:
- **Pass 0, grep half.** `review-sweep.sh` exited `0` with no hits. Every changed path is plugin prose or a `cli/test` suite, and no sweep row covers either.
- **Pass 0, caller half.** The diff adds no exported symbol.
- **Tests.** The new suite is a source guard that reads six fixed files. Task 6's file argues correctly that it owes no `treeGuards` entry under `unit_loop_core.md` → `## The test-run rule` point 8, with `run-gates-park-answer.test.mjs` as precedent. Every flipped-literal case makes its check fail, so no case passes vacuously. Whether the suites pass is Phase G's to establish; this review ran none.
- **Parity** is off (`phases.parity` is `false`), so no parity check applies.
- **Two-pass mode.** `harness-runs/task_plan_point_reviews/fix_review_questions_park_task_plan/` does not exist (per-unit review was off), so Pass 2 had nothing to reconcile.
- **Incidental lead.** The one lead from the planning rounds (architecture review 2: `task_2_plan.md` names case (b) where Task 6 edits case (f)) is a plan-file wording slip. The diff edits case (f) correctly, so it is no finding.

The commit-then-park order, the `Bg` / `C2g` hold, the planning fork's carve-out and the script-driven driver's `PlanningDone`-first decision all hold as the story's `Top risks:` describe.

Two defects remain in the answer route itself:
- A live answer reaches the reviewer without its question (Finding 1).
- Consumption is matched on a path the watcher's archive changes (Finding 2).

---

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the per-item fix loop.** The orchestrator walks the `[ ]` entries below from top to bottom. The commit step (`commit-on-branch.sh --unit`) flips each one to `[x]` as that fix's commit lands. `[ ]` markers anywhere else are informational only.

Each entry resolves to `harness-runs/code_reviews/fix_review_questions_park_code_review/finding_<K>.md` through its `**Finding K**` reference.

1. [x] **Finding 2** — Match a consumed review answer on its `answer_<n>.md` name, so an archived pair is not re-applied _(layer: plugin)_
2. [ ] **Finding 1** — Pair each live answer with the question it answers in the review answer re-dispatch _(layer: plugin)_

---

## Must Fix

### 1. A live answer reaches the re-dispatched reviewer without the question it answers
→ [finding_1.md](fix_review_questions_park_code_review/finding_1.md)

### 2. A consumed review answer reads as pending again once the watcher archives it, because consumption is matched on the full path
→ [finding_2.md](fix_review_questions_park_code_review/finding_2.md)

---

## Should Fix

None.

---

## Nice to Have

None.

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so there is no reference implementation to diverge from, and this section holds no call-out.
