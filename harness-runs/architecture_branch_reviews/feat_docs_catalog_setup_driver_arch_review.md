# Architecture review — feat_docs_catalog_setup_driver

## Context

Branch `feat_docs_catalog_setup_driver`, reviewed 2026-12-23 against `origin/dev`: the 41 changed files outside the run artifacts, in the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 27 run-artifact files excluded from the reviewed diff. The layering holds. The engine constant sits in `records`, the checklist check, the in-memory screen passes and the engine's tables sit in `host`, and argument handling and exit statuses stay in `commands`. Imports point down only, the watcher reaches the driver only as a process, and the new graph has its agreement rows, its function table and its tests. One accompanying item is broken: the new graph's entry in the root schema-validation script is malformed, so that script now fails for every graph. The flow host README also still says the watcher does not launch the driver for the new engine.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Separate the new graph's schema-validation entry from the next flag _(layer: general)_
2. [x] **Finding 2** — Correct which engines the watcher launches the driver for _(layer: devscene-flow-host)_

## Must Fix

### 1. The new graph's schema-validation entry is fused to the next flag, so the graph check fails

→ [finding_1.md](feat_docs_catalog_setup_driver_arch_review/finding_1.md)

## Should Fix

### 2. The flow host README says the watcher does not launch the driver for the `docs` engine

→ [finding_2.md](feat_docs_catalog_setup_driver_arch_review/finding_2.md)
