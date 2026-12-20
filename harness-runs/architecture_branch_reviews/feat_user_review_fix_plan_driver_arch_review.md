# Architecture review — feat_user_review_fix_plan_driver

## Context

Branch `feat_user_review_fix_plan_driver`, reviewed 2026-12-20 against `origin/dev`. The reviewed diff covers 87 files: the fix-planning row and its records in `devscene-flow-host/`, the writer-chain rule in `graphscene/`, the new graph and the watcher hand-off in `cli/`, the dispatch blocks and hand-off text in `plugin/`, and the developer documents, schema text and self-adopted script copies in the `general` layer. 31 run-artifact files excluded from the reviewed diff. The layering holds: the new record readers sit in `records` and import no `graphscene`, the row's rules sit in `host`, `graphscene` is reached only through its public surface, the writer-chain check stays generic inside `engine`, and the new graph, engine row, runner, resolved check, function table and test suites all landed where their conventions documents put them. Two items remain: one plugin file that cites the core's new heading is missing from the citer list, and some park-body prose is held in code instead of in the row's template directory.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — List the fix-implementation fork as a citer of the core's dispatch blocks _(layer: general)_
2. [ ] **Finding 2** — Move the fix-planning park's prose blocks into its template directory _(layer: devscene-flow-host)_

## Must Fix

### 1. List the fix-implementation fork as a citer of the core's dispatch blocks

→ [finding_1.md](feat_user_review_fix_plan_driver_arch_review/finding_1.md)

## Should Fix

### 2. Move the fix-planning park's prose blocks into its template directory

→ [finding_2.md](feat_user_review_fix_plan_driver_arch_review/finding_2.md)
