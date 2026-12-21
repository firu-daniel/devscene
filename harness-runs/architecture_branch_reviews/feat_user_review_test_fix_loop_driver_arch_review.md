# Architecture review — feat_user_review_test_fix_loop_driver

## Context

Branch `feat_user_review_test_fix_loop_driver`, reviewed 2026-12-21 against `origin/dev`. The reviewed diff is 46 files. Most are in the `devscene-flow-host` layer: in `host`, the new `review_gate_fixes.py` and changes to `fix_loop.py`, `fix_item_answers.py`, `open_review_gates.py`, `review_gates_run.py`, `review_gates_exits.py`, `loop_exits.py`, `loop_run.py`, `gates_dispatch.py`, `run_gates.py` and `engine_run.py`; in `records`, the new `test_fix_findings_root` in `records/test_fix_plans.py`; and the suite. The rest is the shipped graph `cli/templates/scripts/flows/user_review_run_gates.graph.json` and its byte-identical self-adopted copy under `scripts/flows/`, one doc comment in `cli/src/config/model.ts`, README and template text in `cli/`, one line in each of two plugin flow documents, and `docs/` and `schemas/` text. 30 run-artifact files excluded from the reviewed diff.

**Headline.** The layering holds. Every new import in `devscene_flow_host` points down: `host` imports `host`, `records` and `graphscene`'s public surface, and `records` imports only `records` and the standard library. The new folder name `TEST_FIX_POINT_REVIEWS_DIRECTORY` is a `Final` in the `records` module that reads it. The new graph's function nodes come with their agreement-check wiring in `devscene-flow-host/tests/core_agreement.py`. The new module has its own docstring rule and its own suite. Two findings remain. Both are the same kind of problem: a responsibility `host/loop_run.py` already owns has been given a second, hand-copied home (`.claude/context/conventions.md` → `### Where a new responsibility goes`).

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — The round's open-fix record callbacks are copied from the fix row _(layer: devscene-flow-host)_
2. [x] **Finding 1** — The round's drive-start restore is a second copy of the fix row's _(layer: devscene-flow-host)_

## Should Fix

### 1. The round's drive-start restore is a second copy of the fix row's
→ [finding_1.md](feat_user_review_test_fix_loop_driver_arch_review/finding_1.md)

### 2. The round's open-fix record callbacks are copied from the fix row
→ [finding_2.md](feat_user_review_test_fix_loop_driver_arch_review/finding_2.md)
