# Architecture review — feat_user_review_fix_loop_driver

## Context

Branch `feat_user_review_fix_loop_driver`, reviewed 2026-12-20 against `origin/dev`: the run driver's new row that implements, reviews and commits a user-review round's fixes (`R3`), across the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 38 run-artifact files excluded from the reviewed diff. The layering holds. The new record readers sit in `records` and import only the standard library and `records`; the row, its answers, its review limit and its started-fix record sit in `host`; imports point down only. The new graph has its shipped-script row, its schema-validation entry, its agreement checks and its phase-table row, and each new module has its own test file. The one finding is a decision left with two owners: the fix plan now records a Should Fix's commit type, and the engine session's unit loop still decides it again.

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — The engine session re-decides a Should Fix's commit type the fix plan already states _(layer: plugin, general)_

## Should Fix

### 1. The engine session re-decides a Should Fix's commit type the fix plan already states

→ [finding_1.md](feat_user_review_fix_loop_driver_arch_review/finding_1.md)
