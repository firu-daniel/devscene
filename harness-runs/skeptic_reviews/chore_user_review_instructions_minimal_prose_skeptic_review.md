# Skeptic Review: chore_user_review_instructions_minimal_prose

## Context

**Branch:** `chore_user_review_instructions_minimal_prose`. **Date:** 2026-12-18. **Reviewed:** the whole branch diff against `origin/dev`, 27 files: the seven user-review instruction files, the sibling instruction files and commands that carry copies of the same text, two developer documents and one shipped README. 39 run-artifact files excluded from the reviewed diff. De-duplicated against the code review (7 findings) and the architecture review (1 finding); `phases.parity` is `false`, so there is no parity review.

One net-new finding, a Should Fix. The branch cut the only sentence saying that a UI test the augment revises goes back to `[ ]`, and no other file says it, so a revised test can be skipped as already passed. The other cuts I traced still have an owner: the escalation points, the resume cases, the round's set, the dev-server rules, the docs-phase auto-skip and the reference reads. No binding is left unbound after `<app_root>` left the fix-plan family.

**Checks.** All of this was done by reading and searching. I read the assertions of five `cli` suites that pin or scan these files (`run-gates-park-answer`, `gate-launcher-entry-points`, `commit-step-calls`, `untrusted-input-corpus`, `review-files-corpus`) against the changed text and found no pin this branch breaks. I ran no test suite and no type check: the Run gates phase does that.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Tell the UI-test plan writer to reset a revised test to `[ ]` _(layer: plugin)_

---

## Should Fix

### 1. Tell the UI-test plan writer to reset a revised test to `[ ]`
→ [finding_1.md](chore_user_review_instructions_minimal_prose_skeptic_review/finding_1.md)
