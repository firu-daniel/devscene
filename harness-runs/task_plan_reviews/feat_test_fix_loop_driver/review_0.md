# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_6_plan.md` — required keywords break the whole-tree type check in a file the task does not own**
   `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `_executor` calls both `GatesPromptBuilder(` and `GatesExecutor(`. Task 6 makes `fix_prompt` and `fix` required, but that caller is Task 8's target. Every unit runs `commands.typecheck` (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 2). `scripts/typecheck.sh` runs `scripts/python-service.sh check`, which runs `mypy` strict over `src` and `tests`. The failure names symbols this unit changed, so it is not an evidence downgrade. `plugin/agents/layer-implementer.md` → **Standing-prohibition disposition.** lists "a failing `<typecheck_cmd>` whose failure this unit's change caused" as an ordinary stop. The index's `## Context` exempts only test suites ("the suites that drive the real graph do not pass"), not the type check.
   **Raised against:** "`GatesPromptBuilder` takes a required keyword `fix_prompt: Callable[[Dispatch], str]`" and "`GatesExecutor` takes a required keyword `fix: Executor`."
   **Must hold:** with Task 6's change alone on top of Tasks 1 to 5, the whole-tree type check passes without an edit outside the task's `### Targets`.
   **Class:** Wrong build
   **Failure:** If the Task 6 implementer does "`GatesPromptBuilder` takes a required keyword `fix_prompt`", then `mypy` reports missing named arguments at both constructor calls in `run_gates_run.py`, a file outside the task's targets, and the unit ends in a `blocker` that parks the run or in an edit to Task 8's file.
   **Fix:** In `task_6_plan.md`, give `fix_prompt` and `fix` defaults that type-check and that fail by name if an `implement` dispatch reaches them (for example `None`, refused with a `ValueError` naming the node), so the existing caller still compiles. Say that Task 8 passes both. In `task_8_plan.md`, restate the two keywords as the ones it passes, no longer as required. If they must end up required, have Task 8 own that change too, with `gates_dispatch.py` added to its targets.

2. **`task_7_plan.md` — the required `fix_loop` keyword breaks the same type check**
   `run_gates_run.py` → `run_gates_row` constructs `RunGatesFunctions(` with no `fix_loop`. Task 7 makes it required, and the call site is Task 8's. The rule and the route are those of finding 1, and the break stands on its own after finding 1 is fixed.
   **Raised against:** "The constructor takes a required keyword `fix_loop: GateFixLoop`."
   **Must hold:** with Task 7's change alone on top of Tasks 1 to 6, the whole-tree type check passes without an edit outside the task's `### Targets`.
   **Class:** Wrong build
   **Failure:** If the Task 7 implementer does "The constructor takes a required keyword `fix_loop: GateFixLoop`", then `mypy` reports a missing named argument at the `RunGatesFunctions(` call in `run_gates_run.py`, a file outside the task's targets, and the unit ends in a `blocker` that parks the run or in an edit to Task 8's file.
   **Fix:** In `task_7_plan.md`, give `fix_loop` a default that type-checks (for example `GateFixLoop | None = None`) and state what the three loop functions answer without one, such as a `Failed("agent", …)` naming the function. Say that Task 8 passes it. In `task_8_plan.md`, restate the keyword the same way.

## Should Fix
1. **`task_4_plan.md` / `task_8_plan.md` / `task_9_plan.md` — `open_fix_units` on an index with no readiness heading.** `has_open_entry` matches `1. [ ]` anywhere in the index, while `read_readiness` raises a `RecordError` when `## Phase 2 Readiness — Ordered Fix List` is absent. On such an index the `fix` arm holds and `pick_entry` parks, but `_held` then calls `open_fix_units`, whose `RecordError` propagates, so the drive ends as a fault instead of `park`. Task 8's drive-start call raises the same way on the next drive. The index's third top risk says this disagreement becomes a park. State in Task 4 what `open_fix_units` returns when the index cannot be read as a readiness list, and add a case. Not graded Must Fix because no writer return producing such an index was shown.
2. **`task_12_plan.md` — the boundary paragraph is not covered.** `devscene-flow-host/README.md` → **The boundary time check.** names only `EverySet` and `UnitBoundary` as rules and says the Run gates row passes `EverySet`. After Task 8 that row wraps it in `GateFixBoundary`. Add the paragraph to the task's work.
3. **`task_4_plan.md` — the `answers` keyword is not named on the producing side.** Task 8 calls `GateFixLoop(…, answers=)`, while Task 4 says only "the drive's `UnitAnswers`". Name the keyword in Task 4.

## Nice to Have
1. **`task_7_plan.md` — the guard case's fixture.** `tests/test_run_gates.py`'s `_OPEN` has no readiness heading, so `1. [ ] **Fix 1** — a` planted through it fails with the `RecordError` message, not the guard's. Say the guard's index carries the heading.
