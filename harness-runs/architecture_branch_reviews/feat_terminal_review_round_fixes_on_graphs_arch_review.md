# Architecture review — feat_terminal_review_round_fixes_on_graphs

## Context

Branch `feat_terminal_review_round_fixes_on_graphs`, reviewed 2026-12-27 as the diff `origin/dev...HEAD`: 55 files in the `devscene-flow-host`, `cli`, `plugin` and `general` layers. 32 run-artifact files excluded from the reviewed diff. The layering holds. No import crosses a layer boundary in a forbidden direction, the new record readers sit in `records` and the new harness rules in `host`, no source module or run-artifact name was added without an owner, the new functions have their tests, the self-adopted copies of the shipped files are byte-identical to their templates, and no graph file changed. One Should Fix concerns state placement: the engine carries a new fact from the fix row to the setup row in memory, outside the place the layer allows for one.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Decide from the records, not from memory, that a restarted round is in its fixes _(layer: devscene-flow-host)_

## Should Fix

### 1. Decide from the records, not from memory, that a restarted round is in its fixes

→ [finding_1.md](feat_terminal_review_round_fixes_on_graphs_arch_review/finding_1.md)
