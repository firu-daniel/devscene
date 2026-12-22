# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
1. **`task_9_plan.md` — the "parked question is gone" test belongs beside `uncommitted_call`, not in the new runner.** Task 9's **The runner.** bullet still has `host/review_complete_run.py` decide, on its own, that *"the saved action is an `Interrupt` at a function node, `host/row_walk.py` → `open_park_nodes` names none, and no answered pair raised by `<flow> <node>` plus `RAISED_BY_SUFFIX` is at the top level"*. `host/single_row.py` → `run_single_row` already makes each part of that test: it calls `open_park_nodes`, builds the `<flow> <node>` + `RAISED_BY_SUFFIX` raisers, filters the answered pairs by them, and asks `answered_function_interrupt` about the saved `Interrupt`. Its docstring also names `uncommitted_call` as *"the one home of a row's re-entry test"*. Built as written, the raiser spelling and the pair filter get a second copy, which can drift from the one that answers `park`.
   Source: `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"A responsibility that already has a home does not get a second one."*).
   **Fix:** have Task 9 add the predicate to `devscene-flow-host/src/devscene_flow_host/host/single_row.py` beside `uncommitted_call`, sharing its raisers and pair filter with `run_single_row`, and list that file under `### Targets`. `run_review_complete_row` then only calls it, discards its walk and narrates `RECHECK_LINE`. This is a Should Fix because the layer is right and the planned behaviour is not wrong. Confirmed by reading `host/single_row.py`, not by running anything.
