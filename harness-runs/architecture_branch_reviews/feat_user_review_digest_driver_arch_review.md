# Architecture review — feat_user_review_digest_driver

## Context

Branch `feat_user_review_digest_driver`, reviewed 2026-12-22 against `origin/dev`, in implemented-solution mode (iteration 0). The diff has 54 files across the `cli`, `plugin`, `devscene-flow-host` and `general` layers. 32 run-artifact files excluded from the reviewed diff.

What the branch does: with `execution.scriptDrivenPlanning` on, the run driver now writes a user-review round's clarification digest and hands off at `R5`. It adds the `user_review_clarification_digest` graph and its `OUTER_LOOP_SCRIPTS` row, and the round's digest row in the flow host's phase table. The new `host/review_digest_run.py` runs that row, and `host/review_digest_flow.py` holds its flow name. `ClarificationDigestFunctions` now serves either engine's ledger entry.

Headline: the layering of the source holds, but two files need a fix before merge. A missing space in `package.json` breaks the schema check for every flow graph, and a leftover probe file is committed under the flow host's tests.

What was checked and holds:

- **Placement and imports:** each new module sits in the layer its work belongs to. `host` imports only `host`, `records` and `graphscene`'s public surface.
- **New engine row:** it has its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its resolved check.
- **New graph:** it has its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry and its load in `tests/test_core_agreement.py`.
- **Constants and commits:** the ledger id `R5c` is a `Final` in `records/ledger.py`, and commits go through the wrapper's existing `clarification-digest` and `ledger-flip` kinds.
- **Tests:** the new row has unit, whole-drive and interruption suites, each opening with the rule it enforces.

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 1** — Separate the new graph's entry from the next `-d` in the schema validation script _(layer: general)_
2. [x] **Finding 2** — Delete the committed probe file from the flow host's tests _(layer: devscene-flow-host)_
3. [x] **Finding 3** — List the round digest row as a `row_ran` recipient in the flow host's conventions document _(layer: general)_

## Must Fix

### 1. The new graph is not registered for schema validation, and the malformed entry stops the whole check
→ [finding_1.md](feat_user_review_digest_driver_arch_review/finding_1.md)

### 2. A leftover probe file is committed in the flow host's test directory
→ [finding_2.md](feat_user_review_digest_driver_arch_review/finding_2.md)

## Should Fix

### 3. The flow host's in-memory-facts rule does not list the round digest row as a `row_ran` recipient
→ [finding_3.md](feat_user_review_digest_driver_arch_review/finding_3.md)
