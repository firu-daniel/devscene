# Architecture review — feat_docs_catalog_driver

## Context

Branch `feat_docs_catalog_driver`, reviewed 2026-12-23 against `origin/dev`: 61 changed files across the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 35 run-artifact files excluded from the reviewed diff. The layering holds: `records` imports neither `host` nor `graphscene`, the host reaches GraphScene through its public surface only, commits go through `commit_points.py`, the new graph has its shipped-table row, its `CORE_FOR_FLOW` and `_FUNCTION_TABLES` entries, its phase row and its runner. Two things do not hold. The new graph's entry in the root schema-validation script is malformed, so that script now refuses to run at all, and the read of the checklist file sits in three `host` modules instead of its `records` reader. The missing resolved check for the new engine row is not a finding: that check belongs to step 6 of `run_engine`, which the `docs` engine never reaches.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Separate the new graph's argument in the schema-validation script _(layer: general)_
2. [x] **Finding 2** — Read the docs checklist file in `records`, once _(layer: devscene-flow-host)_

## Must Fix

### 1. Separate the new graph's argument in the schema-validation script

→ [finding_1.md](feat_docs_catalog_driver_arch_review/finding_1.md)

## Should Fix

### 2. Read the docs checklist file in `records`, once

→ [finding_2.md](feat_docs_catalog_driver_arch_review/finding_2.md)
