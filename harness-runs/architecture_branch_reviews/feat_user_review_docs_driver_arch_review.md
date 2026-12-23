# Architecture review — feat_user_review_docs_driver

## Context

Branch `feat_user_review_docs_driver`, reviewed 2026-12-23 against `origin/dev`: 63 changed files, covering the new `user_review_docs_survey` graph and its `OUTER_LOOP_SCRIPTS` row (`cli`), the park-origin lists and the flow document (`plugin`), the round's docs row and the docs modules it shares with the task run (`devscene-flow-host`), one reader test (`devscene-run-report`), and the schema text, the graph validation and the documents (`general`). 31 run-artifact files excluded from the reviewed diff.

No layer boundary is crossed. The three new modules (`review_docs_flow.py`, `review_docs_run.py`, `open_docs_step.py`) sit in `host` and import only `host`, `records`, `graphscene`'s public surface and the standard library. The accompanying set of a new engine row and a new flow graph is complete: phase table, runner, resolved check, `CORE_FOR_FLOW`, `_FUNCTION_TABLES`, the graph's load in the agreement suite, `validate:graphscene-schema`, and a test file for each new module. What remains is two module docstrings' worth of drift: no Must Fix, one Should Fix, one Nice to Have.

One conventions rule is out of date and is not a finding here, because no implementing run may edit that document: `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth` does not list the round's docs row among the rows handed `row_ran`. The branch already records it as a `stale-rule` in its improvement observations, for a supervised follow-up.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Name the round's docs row in the run driver's narration rule _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Say that the shared docs modules serve both docs graphs _(layer: devscene-flow-host)_

## Should Fix

### 1. Name the round's docs row in the run driver's narration rule

→ [finding_1.md](feat_user_review_docs_driver_arch_review/finding_1.md)

## Nice to Have

### 2. Say that the shared docs modules serve both docs graphs

→ [finding_2.md](feat_user_review_docs_driver_arch_review/finding_2.md)
