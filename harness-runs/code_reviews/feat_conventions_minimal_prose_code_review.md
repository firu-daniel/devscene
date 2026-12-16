# Code Review: feat_conventions_minimal_prose

## Context

**Branch:** `feat_conventions_minimal_prose`
**Date:** 2026-12-16
**Reviewed:** the whole branch diff against `origin/dev`, 13 files:
- the shared conventions skeleton's new rule block (Task 1);
- `layer-implementer`'s reworded entry (Task 2), and its copies in `conventions-writer` and `/devscene:analyze` (Task 3);
- `conventions-reviewer`'s entry, check (18), `C7` and the schema's `check_id` description (Task 4);
- the conventions-document Must Fix rows in `finding_grades.md` and the three Prose-volume reviewers (Task 5);
- the `minimal-prose-corpus` test (Task 6);
- its four `treeGuards` entries and the Gate 8 `C7` plant (Task 7).

20 run-artifact files excluded from the reviewed diff.

**Results:**
- **Entry copies.** The four copies of `## Minimal prose — every line carries a rule` are byte-identical. This was checked by hashing each section from its heading to the next `## ` line. The three **Prose volume** paragraphs are identical to each other.
- **Tests.** The new test's header states its rule. It reads tracked files read-only and drift-tests in memory. This review executed no test. The test and every tree guard run in the Run gates phase.
- **Pass 0 sweep.** `review-sweep.sh` exited `0` with 0 hits, so 0 findings came from it. The sweep rows were read from `origin/dev`, because this run copy has no local `dev`. `<MAIN_REPO>` was resolved by the fallback's clone arm.
- **Pass 0 caller check.** The diff adds no exported symbol, so there is nothing to check.
- **Parity.** Off.
- **Other inputs.** No `**Assumption:**` line is recorded in any task file. The planning rounds carry no `## Incidental findings (not gating)` section. Pass 2 is a no-op: the supplied `per_task_findings_root` does not exist on disk.

**Clean layers.**
- **`general`** (`devscene.config.json`, `docs/development.md`): clean.
  - Each new `treeGuards` entry spells `test` as the single-file argument and `covers` a glob of files the test reads.
  - No line coordinate.
  - The Gate 8 plant names `C1`–`C7` and its false-positive leg names `C7`'s carve-out.

**Findings.** The four below are what remain.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 2** — Drop check (18)'s restated `target: sweep` table exclusion _(layer: plugin)_
2. [ ] **Finding 4** — Point `layer-implementer`'s moved Working-modes sentence at the entry by name _(layer: plugin)_
3. [ ] **Finding 1** — Exempt the project paragraph's required description from `C7` _(layer: plugin)_
4. [ ] **Finding 3** — Keep the rule block out of the shared skeleton footer's "replace everything above" _(layer: cli)_

---

## Must Fix

### 1. `C7` grades the `target: project` member's project paragraph as non-rule prose, though `(4b)` requires that paragraph to say what the project is
→ [finding_1.md](feat_conventions_minimal_prose_code_review/finding_1.md)

### 2. Check (18) restates the `target: sweep` table exclusion that the sweep run list already states
→ [finding_2.md](feat_conventions_minimal_prose_code_review/finding_2.md)

---

## Should Fix

### 3. The shared skeleton's footer still tells a hand-writer to replace everything above it, including the new rule block
→ [finding_3.md](feat_conventions_minimal_prose_code_review/finding_3.md)

### 4. The sentence moved under `## Working modes` in `layer-implementer` still says "this bar" and "the file", which no longer refer to anything
→ [finding_4.md](feat_conventions_minimal_prose_code_review/finding_4.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

None: `phases.parity` is `false`, so there is no reference implementation to diverge from.
