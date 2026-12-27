### 1. Keep the test for a test fix's name in `fix_loop.py`

**Site:** `devscene-flow-host/src/devscene_flow_host/host/gate_units.py` → `GateScope.names` and `_FIX_GATE_ROUND` (`re.compile(r" of gate round ([0-9]+)")`).

**Rules:**
- `.claude/context/conventions.md` → `### Where a new responsibility goes`: "A responsibility that already has a home does not get a second one", and "Before adding a copy of anything, grep for it, and import the owner instead".
- `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: an in-record literal is a `Final` in the module that writes it, and other modules import it from there.

**Problem.** `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py` owns the name of a test fix. `gate_fix_row` and `review_gate_fix_row` build the `park_label`, and `names_review_gate_fix(number)` already answers whether a unit is a test fix of user-review round `number`, in any gate round.

`GateScope.names` answers the same question a second way. It searches the unit for its own copy of the literal ` of gate round `, builds the row for the number it finds, splits that row's `park_label` at `{k}`, and repeats the id pattern `[A-Za-z0-9.]+`.

Both tests run in one typed round: `host/review_gates_run.py` gives `names_review_gate_fix(number)` to `FixItemAnswers`, while `host/terminal_gates.py` gives `scope.names` to `TaskFiles` as `own_unit`. They agree today, so nothing misbehaves. A later change to the label or the id pattern in `fix_loop.py` has to be repeated in `gate_units.py`.

**Fix.**
1. In `host/fix_loop.py`, make the task run's label a `Final` beside `_REVIEW_PARK_LABEL`, for example `_PARK_LABEL: Final = "Finding {k} of gate round {j}"`, and have `gate_fix_row` format it.
2. There too, add `names_gate_fix(unit: str) -> bool`, which fullmatches that label with the id pattern `names_review_gate_fix` uses, for any gate round. Share the id pattern between the two through one `Final`. Name the new function in the module docstring where `names_review_gate_fix` is described.
3. In `host/gate_units.py`, give `GateScope` a field `names_fix: Callable[[str], bool]`. `TASK_GATES` passes `names_gate_fix`, and `round_gates(number)` passes `names_review_gate_fix(number)`.
4. Reduce `GateScope.names` to `plan_round(unit, self) is not None or self.names_fix(unit)`, and delete `_FIX_GATE_ROUND`. Keep `import re`, which `plan_round` still uses. The plan's own name, `PLAN_UNIT` and `ROUND_PLAN_UNIT`, stays in `gate_units.py`, its owner.
5. In `devscene-flow-host/tests/test_fix_loop.py`, add cases for `names_gate_fix`: it holds for `Finding 3 of gate round 1` and `Finding 1.2a of gate round 11`. It does not hold for `Finding 3 of gate round 1 of user-review round 2`, for `the test fix plan of gate round 1`, or for a matching name with text after it.

The answers of `GateScope.names` do not change, so its existing cases in `devscene-flow-host/tests/test_gate_units.py` keep their expected values.
