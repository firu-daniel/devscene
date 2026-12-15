# Code Review: fix_park_point_no_work

## Context

**Branch:** `fix_park_point_no_work`
**Date:** 2026-12-15
**Reviewed:** the whole branch diff against `origin/dev`, covering Tasks 1–5. Task 1 adds the `park_point_landed` → `advance` route to the six shipped unit-loop graphs under `cli/templates/scripts/flows/`. Task 2 adds the outcome to the `layer-implementer` contract and to `plugin/schemas/layer-implementer.return.json`. Task 3 routes it through `unit_loop_core.md`, `plan_orchestration_instructions_core.md` and `user_review_fixes_instructions_core.md`. Task 4 makes the flow host's `EntryLoopExecutor` leave `UnitNotes.report_implemented` uncalled for the outcome and adds its narration clause, the canonical `entry_loop_document` and its tests. Task 5 adds the decision bullet in `docs/flow-graph-walker.md` and refreshes the self-adopted `scripts/flows/` copies. 14 run-artifact files excluded from the reviewed diff.

Pass 2 had nothing to reconcile: `harness-runs/task_plan_point_reviews/fix_park_point_no_work_task_plan/` does not exist, so no per-unit review files were found. No planning round recorded an incidental finding, and no task plan records an `**Assumption:** ` line.

**Tests.** Every accompanying test the touched layers require is present. In `test_entry_loop_graph.py`, the landed park point skips review, commits without `--require-work` and ticks on both variants, and an `implemented` unit with no work file is still refused and redone. In `test_loop_prompts.py`, a fresh `UnitNotes` still requires work, an `implemented` layer brings the requirement back, and the clause sits beside a disposition. In `test_run_gates_agreement.py`, the route is pinned to exactly `{"to": "advance", "reset": "iteration"}` in all five loop flows and in Run gates. A missing route makes that assertion fail, which meets the ledger's "must route to X" lesson. This review ran no suite. Whether these tests pass is for the Run gates phase to establish.

**Pass 0 sweep.** `review-sweep.sh` exited `0` with no hits, so no sweep finding was filed. In the caller check (half (b)), `PARK_POINT_LANDED_OUTCOME` is imported by `devscene-flow-host/tests/entry_loop_graph.py`. `PARK_POINT_LANDED_PREFIX` is a module-level `Final` constant used inside its own module, like the `DISPOSITIONED_PREFIX` / `ALREADY_PASSING_PREFIX` precedent beside it, so it is wired rather than dead. Parity is not reviewed: `phases.parity` is `false`.

The guarantee from `feat_commit_push_tick` holds. A drive entered past `pick` starts with a fresh `UnitNotes`, so `require_work` is true, and only a unit every layer of which closed without work in this drive commits without `--require-work`.

**`cli`:** clean. The six graph templates declare `park_point_landed` in `vocabulary.outcomes` and route it on `implement`. The canonical generator is held against them by the agreement tests, and per the closing-variant check, `task_run_gates` routes it the same way.

**`general`:** clean. `scripts/flows/` is byte-identical to `cli/templates/scripts/flows/` (`git diff --no-index` prints nothing). The `docs/flow-graph-walker.md` decision bullet states what was decided, the date and the reason, and the two updated `--require-work` sentences match the code.

---

## Phase 2 Readiness — Ordered Fix List

1. [x] **Finding 2** — Drop the restated no-file-changed clause from `layer-implementer`'s `outcome` field _(layer: plugin)_
2. [x] **Finding 3** — Scope the `cause` field's detail-file `**Cause:**` line to `prohibited` and `already_passing` _(layer: plugin)_
3. [x] **Finding 1** — Narrate one `park point landed:` clause per unit, the first park-point layer's _(layer: devscene-flow-host)_

---

## Must Fix

### 1. The host narrates a `park point landed:` clause for every park-point layer, where the unit loop states one per unit
→ [finding_1.md](fix_park_point_no_work_code_review/finding_1.md)

### 2. `layer-implementer`'s `outcome` field repeats the no-file-changed condition its own admission test already states
→ [finding_2.md](fix_park_point_no_work_code_review/finding_2.md)

---

## Should Fix

### 3. The `cause` field ties a `park_point_landed` cause to a detail-file `**Cause:** ` line no park point writes
→ [finding_3.md](fix_park_point_no_work_code_review/finding_3.md)
