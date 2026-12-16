# Code Review: chore_review_agents_minimal_prose

## Context

**Branch:** `chore_review_agents_minimal_prose`
**Date:** 2026-12-16
**Reviewed:** the whole diff against `origin/dev`. It changes 10 files, all under `plugin/agents/` (38 insertions, 40 deletions): `architecture-reviewer.md`, `branch-reviewer.md`, `business-parity-reviewer.md`, `docs-reviewer.md`, `layer-reviewer.md`, `prompt-injection-reviewer.md`, `review-plan-reviewer.md`, `skeptic-reviewer.md`, `task-plan-reviewer.md` and `ui-tests-plan-reviewer.md`. These are the four tasks of the story plan. 11 run-artifact files excluded from the reviewed diff.

**Headline conclusions.**

- **Scope.** All ten files the task prompt's `## Decided` list names were changed. No file outside that list was touched.
- **Cuts checked.** Every cut was checked against the text around it and against the tree:
  - **No dropped edge case.** Every cut was rationale, narrative about another component, or an anecdote. Examples: "strands the flow with no error message", "coherence guardian", the `iteration >= 5` escalation narrative, three of the skeptic reviewer's "Real escape" parentheticals, and "Pass 2 reads these items later". Where a cut sentence pointed at a rule, the rule is still stated where it lives:
    - the whole-method read in `business-parity-reviewer.md` → `## Process` step 3;
    - the no-plan guard in `ui-tests-plan-reviewer.md` → `## Process` step 0;
    - checks 1, 3 and 4 being `branch-reviewer`'s too, in the skeptic reviewer's `Checks 1, 3 and 4 are` sentence.
  - **No stale shared block.** A grep of every distinctive cut substring over `plugin cli/test cli/templates devscene-flow-host/tests docs scripts` finds no copy left in a shared block. The skeptic reviewer's check 2 `(Real escapes: …)` was kept on purpose (Task 1), because it carries the fully-qualified-host case. The remaining matches are of two kinds. Some are in files outside this branch, which belong to `chore_writer_agents_minimal_prose`: "caller bug, not a licence" in the writer and QA agents, and "writer and reviewer cannot disagree" in `conventions-reviewer.md`. The others are in instruction files, whose `iteration >= 5` is operative there.
  - **No pinned phrase removed.** None of the phrases pinned in `cli/test/minimal-prose-corpus.test.mjs` and `cli/test/direct-instruction-corpus.test.mjs` was touched (the **Prose volume** paragraph and the `### Must Fix triggers` rows).
- **Tests.** No test was added or edited, and none is owed: no cut touches a pinned literal. This review ran no suite. Whether the suites pass is the Run gates phase's to establish.
- **Pass 0 sweep.** `review-sweep.sh` printed no hits (0 hits, 0 findings). The caller check (half (b)) found nothing to check: the diff is Markdown only and adds no exported symbol.
- **Planning leads.** The planning rounds' `## Incidental findings (not gating)` sections gave no leads.
- **Pass 2.** The per-unit findings root `harness-runs/task_plan_point_reviews/chore_review_agents_minimal_prose_task_plan/` does not exist, so Pass 2 had nothing to reconcile.
- **Parity.** `phases.parity` is `false`, so there is no parity cross-check and no call-out.
- **Finding.** One Nice to Have remains: a reworded phase-gate sentence that now reads as a description rather than an instruction.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Restate the UI-test plan reviewer's phase-gate sentence as an instruction _(layer: plugin)_

---

## Nice to Have

### 1. The UI-test plan reviewer's phase-gate sentence was reworded from an instruction into a description
→ [finding_1.md](chore_review_agents_minimal_prose_code_review/finding_1.md)
