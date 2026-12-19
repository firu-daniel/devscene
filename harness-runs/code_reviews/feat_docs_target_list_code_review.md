# Code Review: feat_docs_target_list

## Context

**Branch:** `feat_docs_target_list`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`: the `docs-targets` artifact kind and the state-dir templates (Task 1), the rewritten docs phase (Task 2), the forks, ledger module and flow document that point at it (Task 3), `DOCS_TARGETS` (Task 4), the run summary's reader and docs line (Task 5), and the self-adopted copies with `docs/instruction-files.md` (Task 6). 22 run-artifact files excluded from the reviewed diff.

The format `docs_phase_instructions.md` writes and the one `docs_targets.py` reads agree line for line, and every entry state a resumed session can meet has one next action. These suites were run and pass: the three changed `devscene-run-report` test files (63 cases) and that package's type check, `devscene-flow-host`'s `test_branch_artifacts.py` (3 cases), and nine `cli` files, the two changed suites and seven corpus guards (182 cases). The full suite is the Run gates phase's. The Pass 0 sweep exited 0 with no hits, so none became a finding, and every new exported symbol has a caller outside its file. A probe over a throwaway repository confirmed that the since-last-survey range lists a hand-made commit and leaves out both a default-branch merge and a commit made after `<end>`; it also gave Finding 2. Parity is off. `per_task_findings_root` does not exist on disk, so there were no per-unit findings to reconcile.

The three `**Assumption:**` lines in the task plans were judged against the diff; each is implemented as stated. `DOCS_TARGETS` has one Python user today; its place in `branch_artifacts.py` follows `.claude/context/devscene-run-report.md` → `## Records, and how one is read`, so it is not a finding.

- `devscene-flow-host`, no finding: the name's owner module, its `Final` template form, the docstring's statement of the source it follows, and the literal expected value in its test came back clean.
- `devscene-run-report`, no finding: layer placement, the import boundary, reading at `HEAD`, `RecordError` texts, one-field `Unreadable`, one-line rendering, `Final` constants and a case per form came back clean.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Drop the resume clauses the two forks restate from the docs phase _(layer: plugin)_
2. [ ] **Finding 5** — List the docs phase among the files that use a mode binding _(layer: general)_
3. [ ] **Finding 2** — Count the documentation tree as non-product in the nothing-to-survey test _(layer: plugin)_
4. [ ] **Finding 3** — Retry a refused document commit once before closing its target _(layer: plugin)_
5. [ ] **Finding 4** — Make the diff-base guard cover ranges ending in `<end>` _(layer: cli)_

## Must Fix

### 1. Both autonomous forks restate the docs phase's resume rule
→ [finding_1.md](feat_docs_target_list_code_review/finding_1.md)

## Should Fix

### 2. The phase's own documents defeat the nothing-to-survey test in a later round
→ [finding_2.md](feat_docs_target_list_code_review/finding_2.md)

### 3. One ref race permanently skips a document that was written and reviewed
→ [finding_3.md](feat_docs_target_list_code_review/finding_3.md)

### 4. The diff-base guard no longer covers the docs phase's commands
→ [finding_4.md](feat_docs_target_list_code_review/finding_4.md)

### 5. The binding registry omits the docs phase, which now uses `<commit_call>`
→ [finding_5.md](feat_docs_target_list_code_review/finding_5.md)
