# Code Review: chore_commands_minimal_prose

## Context

**Branch:** `chore_commands_minimal_prose`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev`: 16 files under `plugin/commands/` (87 insertions, 177 deletions), all in the `plugin` layer. They are Task 1 (`analyze.md`), Task 2 (`branch-answer.md`, `branch-pause.md`, `branch-resume.md`, `branch-status.md`, `branch-user-review.md`), Task 3 (`branch-prompt.md`, `branch-qa-test.md`, `branch-start-plan-semi-autonomous.md`, `branch-start-user-review-fix-plan.md`, `README.txt`) and Task 4 (the two semi-autonomous implement commands and the three autonomous engine commands). 11 run-artifact files excluded from the reviewed diff.

The branch edits no test, and none is owed: the change is prose cuts to command files. The tests that read these files pin phrases this branch does not touch, and they were checked against the diff:

- `cli/test/conventions-provenance-line.test.mjs` pins the (4a)/(4b) provenance phrases of `analyze.md`. They are still present.
- `cli/test/minimal-prose-corpus.test.mjs` pins the `## Minimal prose — every line carries a rule` section of `analyze.md`. That section is unchanged.
- `devscene-flow-host/tests/core_agreement.py` maps the setup flow to `branch-start-plan-autonomous.md`. Steps 1–4 there are unchanged.

Whether the suites pass is the Run gates phase's to establish. Every heading or step another file cites in these commands still resolves: `analyze.md` → (4a)/(4b)/(4c)/(4e) and step 1, the steps of `branch-start-plan-autonomous.md`, and `branch-prompt.md` → step 2. The only headings removed are the two `## Note` sections, and nothing cites them. No `## Resolved values` row was removed while its token was still in use. The `<parity_vocabulary>` rows left `branch-implement-plan-semi-autonomous.md` and `branch-start-user-review-fix-plan.md` along with their last use. The corpus-axis cap that `analyze.md` (4d.0) now cites instead of restating is stated in `conventions-writer.md` → `## Invocation contract`.

Pass 0 sweep: `review-sweep.sh` exited `0` with no hits, so no finding came from it. Pass 0 caller check: the diff adds no exported symbol, since every change is Markdown or text. Pass 2: `harness-runs/task_plan_point_reviews/chore_commands_minimal_prose_task_plan/` does not exist (per-unit review was off), so nothing carried over. No planning round recorded an incidental finding. No task plan carries an `**Assumption:**` line. `phases.parity` is `false`, so no parity cross-check ran.

That leaves two findings. One is an edge case cut from `analyze.md` step (4a). The other is a sentence the rewrite added that repeats step 4.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Delete the sentence in `branch-implement-plan-semi-autonomous.md` → `## Context` that repeats step 4 _(layer: plugin)_
2. [ ] **Finding 1** — Restore the untouched-skeleton edge case to `analyze.md` step (4a)'s flipped-default paragraph _(layer: plugin)_

---

## Must Fix

### 1. Step (4a)'s flipped-default rule now reads as covering untouched skeletons, after the cut of its "Nothing else moves" edge case
→ [finding_1.md](chore_commands_minimal_prose_code_review/finding_1.md)

### 2. The rewritten `## Context` of `branch-implement-plan-semi-autonomous.md` adds a sentence that repeats step 4
→ [finding_2.md](chore_commands_minimal_prose_code_review/finding_2.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
