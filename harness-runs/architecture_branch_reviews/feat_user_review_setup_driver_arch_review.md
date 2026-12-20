# Architecture review — feat_user_review_setup_driver

## Context

Branch `feat_user_review_setup_driver`, reviewed 2026-12-20 against `origin/dev`. The review covers the implemented branch diff: the user-review setup graph and the run driver's `user_review` engine (`devscene-flow-host`), the watcher launch and shipped templates (`cli`), the split `RU` / `R4` ledger entries and the driver-started round (`plugin`), and the schema text, developer documents and self-adopted script copies (`general`). 25 run-artifact files excluded from the reviewed diff. Layer placement and dependency direction hold: no import points up or past a neighbour, the new graph carries its table row, agreement checks, schema validation and tests, and the copies under `scripts/` match their templates. No Must Fix. Three Should Fix findings remain, all in `devscene-flow-host`: one per-engine rule over a record sits in the `commands` layer, and two in-record literals are spelled in more than one module.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Import the engine ids from their owner _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — Give the screening record line one owner _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — Move the per-engine closing label into the host layer _(layer: devscene-flow-host)_

## Should Fix

### 1. Import the engine ids from their owner

→ [finding_1.md](feat_user_review_setup_driver_arch_review/finding_1.md)

### 2. Give the screening record line one owner

→ [finding_2.md](feat_user_review_setup_driver_arch_review/finding_2.md)

### 3. Move the per-engine closing label into the host layer

→ [finding_3.md](feat_user_review_setup_driver_arch_review/finding_3.md)
