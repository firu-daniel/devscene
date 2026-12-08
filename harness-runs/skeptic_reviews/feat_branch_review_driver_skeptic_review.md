# Skeptic Review: feat_branch_review_driver

## Context

**Branch:** `feat_branch_review_driver`. **Date:** 2026-12-08. **Reviewed:** the whole-branch diff against `origin/dev`, 57 files: the `task_branch_review` graph, the watcher mirror and their tests (`cli`); the Phase B/C driver notes and the `Bg`/`Bm` tick order (`plugin`); `records/git_tracked.py`, `records/review_park.py`, `host/stale_review.py`, the `MetaReview` / `ReviewAnswers` / `ReviewMemory` machinery, `CODE_REVIEW_ROW`, `BRANCH_REVIEW_PHASE`, the loop entry, exits and engine `_held` (`devscene-flow-host`); and the docs and schema (`general`). 40 run-artifact files excluded from the reviewed diff. **De-duplicated against:** `harness-runs/code_reviews/feat_branch_review_driver_code_review.md`, whose three findings are all `[x]`. There is no parity review: `phases.parity` is `false`. No end-of-branch architecture review is committed; the `architecture_reviews/feat_branch_review_driver/` rounds are planning rounds and carry no incidental findings. No task file records an `**Assumption:** ` line.

**Checks run.**
- **Check 1.** Every new public symbol under `devscene-flow-host/src` was traced to a caller.
- **Check 2.** The parity leg is inert. The runtime-address leg was run: the B.1 and B.2 dispatch blocks' placeholders were composed against `CODE_REVIEW_ROW`'s tokens and the core's `## Setup` paths, and all of them resolve.
- **Check 3.** Every citation was opened, including `#551` (`8bc63e9e Fix review questions park (#551)`) and the core's **A resumed session.** / `<park_answer_lookup>` sections. Each says what the code claims.
- **Check 4.** The tick-order and the counted-within-one-drive divergences were checked against the core and the autonomous fork.
- **Check 5.** The resume, park and answer routes were walked across drives.

**Headline.** The route agrees with the core, and the stale-index removal, the pending-answer test and the answer consumption are wired. The code review's Pass 0 said no new symbol was dead. Two are: findings 1 and 2. Neither changes a runtime result, so both are Should Fix. One cross-drive route parks a review question without its questions: a `questions_push` push held, or a `commit_questions` that failed, and the park answered. That was returned as a question. The user's answer (option (b)) makes it finding 3: such a drive enters B.1 again, and the empty-memory fallback becomes an escalation guard.

Park answer consumed: harness-runs/clarifications/feat_branch_review_driver/answer_3.md

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Delete the unused `META_COUNTER` constant from `host/entry_loop.py` _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Delete the unused `ReviewAnswers.kept()` method, its docstring clause and its test _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Enter B.1 instead of continuing an answered `commit_questions` / `questions_push` park, and escalate a review-question park with no captured questions _(layer: devscene-flow-host)_

---

## Must Fix

### 3. An answered park at `commit_questions` or `questions_push` continues into a review-question park with no questions in it
→ [finding_3.md](feat_branch_review_driver_skeptic_review/finding_3.md)

---

## Should Fix

### 1. `META_COUNTER` names a counter that no graph declares, and nothing reads it
→ [finding_1.md](feat_branch_review_driver_skeptic_review/finding_1.md)

### 2. `ReviewAnswers.kept()` has no production caller: `_held` reads the pending pairs from disk instead
→ [finding_2.md](feat_branch_review_driver_skeptic_review/finding_2.md)

---

## Nice to Have

_None._

---

## Out of scope / verified-OK (intentional divergences / call-outs)

- **`Bg` rides B.3's commit (`--flip Bg`), then `Bm` is flipped alone.** This diverges from the engine session's B.3, which flips nothing, and the branch restates it in `plan_orchestration_instructions_autonomous.md` → `## Override G` and `autonomous_pause_and_ledger.md` → `### 1.3 Templates`.
  - Leg 1: nothing of the engine session's intended behaviour is dropped. Both entries still flip only after the meta-review's `PASS`.
  - Leg 2: it matches the A1.5/A2 rows' precedent, `commit_review` with `--flip <review_entry>`.
  - It survives the two-leg test.
- **The meta-review cap is counted within one drive.** This matches the core's `### B.2`, which resets `iteration` at each loop start. It survives.
