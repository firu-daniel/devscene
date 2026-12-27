# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a round's layer reviewer is handed out as the test fix plan, not as the fix it reviews**
   A task run's gates have no `review` node, so `host/terminal_gates.py` → `TerminalGates._unit_at` names the plan at every node but one: `if node != IMPLEMENT_NODE: return plan_unit(j)`. `user_review_run_gates` dispatches `layer-reviewer` at `review` (`fix_loop.REVIEW_NODE`). Task 2 lists each other place where a reviewed fix differs (the screening check, `prepare_gates`, the row given to `GuardedLoopFunctions`, `GateFixLoop.restored`), but only says that unit names come from the scope. It never says that `review` belongs to the fix. Task 1 covers `review` in `gate_units` alone, which answers for a saved walk, not for a hand-out. Task 4 only composes `TerminalGates`, and `terminal_gates.py` is not among its targets.
   With the node test unchanged, `hold` calls `TaskFiles.hand_out` with the plan's name. That differs from the open fix's name, so `hand_out` takes every present change, the implementer's included, as the user's (`self._users = self._users_now()`). `for_commit` then leaves those files out.
   **Raised against:** "`TerminalGates`, `prepare_gates` and `GuardedGatesFunctions` take a `GateScope`, `TASK_GATES` by default. Every round they resolve, plan path, unit name and row comes from it."
   **Must hold:** The task states that, in a round's scope, an agent handed out at `implement` or at `review` is recorded under the open fix's name, and only the plan's agents (`write`, `revise`, `arch`) under the plan's. A test of the task holds this.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2 and passes the scope through `TerminalGates` with `_unit_at`'s `node != IMPLEMENT_NODE` test as it is, then handing out a test fix's layer reviewer records the plan as the open unit, the implementer's files count as the user's, and the fix's commit leaves them out.
   **Fix:** In `task_2_plan.md`, extend the first or second Work bullet: `TerminalGates._unit_at` names the scope's first open fix at `implement` and at `review`, and the plan at the plan's own nodes. Add a Verification case to `test_terminal_gates.py`: with a round's scope, an implementer changes a source file and returns, the layer reviewer is handed out, held and returns; the open unit is still that fix, and `for_commit` lists the source file and the review file as the run's.

## Should Fix
1. **`task_16_plan.md` — two docstrings will cite a lookup that is gone.** `devscene-flow-host/src/devscene_flow_host/records/clarifications.py` (`pairs_naming`) and `devscene-flow-host/src/devscene_flow_host/records/review_park.py` (`pairs_naming_index`) say they read "as the autonomous user-review fork's `<park_answer_lookup>` row does", citing that fork's `## Mode contract — bindings`. Task 16 binds the row to `none`, and no task targets either module. Have a flow-host task state the rule in both docstrings themselves.
2. **`task_12_plan.md` — a possible target is not listed.** "What is there" tells the implementer to fix `host/observations.py` when a case fails for a reason in the source, but `### Targets` names the test file alone. List the module as a target, limited to that case.
