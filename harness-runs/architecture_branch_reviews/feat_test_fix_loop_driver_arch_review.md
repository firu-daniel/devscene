# Architecture review — feat_test_fix_loop_driver

## Context

Branch `feat_test_fix_loop_driver`, reviewed 2026-12-13 against `origin/dev`: the Run gates fix loop (G.4, G.5) and the round-cap park on the run driver. Reviewed: the flow graph template, the flow host's `host/` modules, its suites and README, the Phase G prose, the schema, and the pages under `docs/`. 22 run-artifact files excluded from the reviewed diff. Headline: layer placement and dependency direction hold. The new loop has its own module in `host`, its park text is package data, and the function table, agreement checks, README and schema/model/docs entries moved together. No Must Fix. One Should Fix: a constant is imported through a re-export rather than from its defining module.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Import `IMPLEMENT_NODE` from its defining module, not through `gates_dispatch` _(layer: devscene-flow-host)_

## Must Fix

None.

## Should Fix

### 1. Import `IMPLEMENT_NODE` from its defining module, not through `gates_dispatch`

→ [finding_1.md](feat_test_fix_loop_driver_arch_review/finding_1.md)

## Nice to Have

None.
