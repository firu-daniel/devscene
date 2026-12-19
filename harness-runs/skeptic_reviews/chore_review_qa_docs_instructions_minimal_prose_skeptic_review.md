# Skeptic Review: chore_review_qa_docs_instructions_minimal_prose

## Context

**Branch:** `chore_review_qa_docs_instructions_minimal_prose`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, 39 files in `plugin`, `cli` and `general`. 37 run-artifact files excluded from the reviewed diff. De-duplicated against the committed code review (2 findings) and architecture review (1 finding). Parity is off, so no parity review exists. The planning rounds left no incidental findings.

**Conclusion:** the cuts keep the behaviour they touch, with two net-new findings. One sentence pair this branch wrote into the prompt-injection screen repeats rules the same file already states. The new table of code that cites the screen's steps by number leaves out two citations.

Checked by reading, with no test suite run:

- The exits the branch states agree with `scripts/commit-on-branch.sh`: a front-end call exits 4 when the branch moved, and the plain form the docs flows use exits 1.
- The park text that `scripts/prompt-injection-screen.sh` writes carries the edit and resume routes cut from the screen file.
- The closed citer lists of `finding_grades.md` and `plan_review_rounds.md`, which no test holds, match the plugin files that name each module.
- The one recorded assumption, in Task 17 (the second call after exit 4 runs without the machine-path check), is implemented as stated and is sound: the file holds its committed content again at that point.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Delete two repeated rules from the prompt-injection screen _(layer: plugin)_
2. [x] **Finding 2** — Complete the table of code that cites the screen's steps by number _(layer: general)_

---

## Must Fix

### 1. The prompt-injection screen states two of its rules twice
→ [finding_1.md](chore_review_qa_docs_instructions_minimal_prose_skeptic_review/finding_1.md)

---

## Should Fix

### 2. The table of code that cites the screen's steps by number leaves out two citations
→ [finding_2.md](chore_review_qa_docs_instructions_minimal_prose_skeptic_review/finding_2.md)
