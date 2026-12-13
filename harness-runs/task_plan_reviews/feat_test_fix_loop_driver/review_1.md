# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_4_plan.md` / `task_8_plan.md` / `task_9_plan.md` — `open_fix_units` on an index with no readiness heading.** `records/test_fix_plans.py` → `has_open_entry` matches `1. [ ]` anywhere in the index, while `records/readiness.py` → `read_readiness` raises a `RecordError` when `## Phase 2 Readiness — Ordered Fix List` is absent. On such an index the `fix` arm holds and `pick_entry` parks, but Task 9's `_held` then calls `open_fix_units`, whose `RecordError` propagates, so the drive ends as a fault instead of `park`. Task 8's drive-start call raises the same way on the next drive. Task 7's guard covers only an index that has the heading. State in Task 4 what `open_fix_units` returns when the index cannot be read as a readiness list, and add a case. Not a Must Fix: no writer return that produces such an index was shown.
2. **`task_12_plan.md` — the boundary paragraph is not covered.** `devscene-flow-host/README.md` → **The boundary time check.** names `EverySet` and `UnitBoundary` as the rules. After Task 8 the Run gates row wraps its `EverySet` in `GateFixBoundary`, which that paragraph would not mention. It is descriptive text with no step that fails.
3. **`task_4_plan.md` — the `answers` keyword is not named on the producing side.** Task 8 calls `GateFixLoop(…, answers=)`, while Task 4 says only "the drive's `UnitAnswers`". Task 8 depends on Task 4 and can read the built signature, so nothing is blocked.

## Nice to Have
1. **`task_7_plan.md` — the guard case's fixture.** `tests/test_run_gates.py` → `_OPEN` is planted with no readiness heading in mind, so a guard case built on an index without the heading fails with the `RecordError` message rather than the guard's. Say the guard's index carries the heading.
