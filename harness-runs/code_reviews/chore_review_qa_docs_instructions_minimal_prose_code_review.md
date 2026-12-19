# Code Review: chore_review_qa_docs_instructions_minimal_prose

## Context

**Branch:** `chore_review_qa_docs_instructions_minimal_prose`
**Date:** 2026-12-19
**Reviewed:** the whole branch diff against `origin/dev`, 39 files: the review, QA, docs and input-handling instruction files cut to the minimal-prose bar, with the shared sentences they carry in other plugin files (`plugin`); the two corpus suites that follow the moved citer lists (`cli`); `docs/instruction-files.md` and the `treeGuards` entries in `devscene.config.json` (`general`). 33 run-artifact files excluded from the reviewed diff.

The cuts keep the behaviour they touch. No cut wording the probe searched for is left in `plugin/` outside `plugin/docs/AUTONOMOUS_FLOW.md`, a document for people. Every heading and label the tree cites in `plugin/instructions/` still resolves, and the five moved citer lists match the plugin files that cite each module. The `exit 4` the branch adds to three exit lists is what `scripts/commit-on-branch.sh` returns for the `--artifact` form when the branch moved. This review ran no test suite; the Run gates phase establishes whether the tests pass. The Pass 0 sweep had no hits, and the branch adds no exported symbol. The per-unit findings folder does not exist, because per-unit review was off, so nothing was carried over. Parity is off.

The one recorded assumption, in Task 17 (the second call after exit 4 runs without the machine-path check), is implemented as stated.

- `cli`: no finding. Clean checks: each suite's header states the rule it enforces, no fixture sits in the checkout, refusals are asserted on the exact problem, and both tree-reading suites have a `treeGuards` entry for the document they now read.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Delete the two repeated rules from the observations file _(layer: plugin)_
2. [ ] **Finding 2** — Add the missing citers to the `prompt_injection_screen.md` list _(layer: general)_

---

## Must Fix

### 1. The observations file states two of its rules twice
→ [finding_1.md](chore_review_qa_docs_instructions_minimal_prose_code_review/finding_1.md)

---

## Should Fix

### 2. The `prompt_injection_screen.md` citer list leaves out files that name its headings
→ [finding_2.md](chore_review_qa_docs_instructions_minimal_prose_code_review/finding_2.md)
