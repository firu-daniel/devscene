# Code Review: chore_user_review_instructions_minimal_prose

## Context

**Branch:** `chore_user_review_instructions_minimal_prose`. **Date:** 2026-12-18. **Reviewed:** the whole branch diff against `origin/dev`, 25 files: the seven user-review instruction files, twelve other instruction files and three commands that carry or describe the same text, two developer documents and one shipped README. 30 run-artifact files excluded from the reviewed diff.

The cuts hold up. The resume cases, the review round's set, the clarification reroute and the order of the closing ledger flip all keep their rules and edge cases, and every binding a core declares is still bound by its forks after `<app_root>` left the fix-plan family. What is left is small: three sentences that add nothing to a rule already stated, one command that still carries a copy of cut text, one wrong table cell, one stale citer entry and some lost newlines.

**Checks.** The mechanical sweep ran with no hits (exit 0), so it produced no finding. The local `dev` ref does not exist in this run copy, so the sweep document was read from `origin/dev`. The diff adds no exported symbol. A read-only probe compared the text this branch removed with the tracked files outside `harness-runs/`, `examples/` and the research folders, and compared each citer list with the files it names; findings 4, 6 and 7 rest on it. This review ran no test suite and no type check: the Run gates phase does that. `phases.parity` is `false`, so no parity check applies. No per-unit review files exist for this branch, so nothing was carried over.

**Clean layers.** `cli`: the one changed file is a shipped README under `cli/templates/`, in the right place, stating its reason directly instead of citing a passage this branch cut. `general`: the notes moved into `docs/instruction-files.md` sit in the document that owns them, and the `docs/flow-graph-walker.md` entry is dated like its neighbours.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Cut the sentence that repeats where the dispatch-cap halt goes _(layer: plugin)_
2. [x] **Finding 1** — Cut the second "never skip on an absent index" rule from Phase QA _(layer: plugin)_
3. [ ] **Finding 5** — Drop Phase QA from the commit-call row's Used at cell _(layer: plugin)_
4. [ ] **Finding 6** — Remove the autonomous fix-plan fork from the plan-review-rounds citer list _(layer: plugin)_
5. [ ] **Finding 3** — Cut the reason behind the run-copy wrapper ban in both forks _(layer: plugin)_
6. [ ] **Finding 4** — Apply this branch's cuts to the supervised fix command _(layer: plugin)_
7. [ ] **Finding 7** — Restore the final newlines and one blank line the cuts removed _(layer: plugin)_

---

## Must Fix

### 4. Apply this branch's cuts to the supervised fix command, which still carries a copy
→ [finding_4.md](chore_user_review_instructions_minimal_prose_code_review/finding_4.md)

### 1. Cut the second "never skip on an absent index" rule from Phase QA
→ [finding_1.md](chore_user_review_instructions_minimal_prose_code_review/finding_1.md)

### 3. Cut the reason behind "Never call the run copy's own copy of the wrapper"
→ [finding_3.md](chore_user_review_instructions_minimal_prose_code_review/finding_3.md)

### 2. Cut the sentence that repeats where the dispatch-cap halt goes
→ [finding_2.md](chore_user_review_instructions_minimal_prose_code_review/finding_2.md)

---

## Should Fix

### 6. Remove the autonomous fix-plan fork from the `plan_review_rounds.md` citer list
→ [finding_6.md](chore_user_review_instructions_minimal_prose_code_review/finding_6.md)

### 5. Drop Phase QA from the `<commit_call>` row's `Used at` cell
→ [finding_5.md](chore_user_review_instructions_minimal_prose_code_review/finding_5.md)

---

## Nice to Have

### 7. Restore the final newlines and one blank line the cuts removed
→ [finding_7.md](chore_user_review_instructions_minimal_prose_code_review/finding_7.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`.
