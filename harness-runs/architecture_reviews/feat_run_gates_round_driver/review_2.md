# Architecture review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_14_plan.md` adds a third copy of the function-node self-park predicate in `host/engine_run.py`.** The new `_run_gates_resolved` is told to *"Restate the predicate here rather than importing the private `_self_park`"*. The same predicate already lives in `host/planning_entry.py` → `_self_park` and, inline, in `host/setup_run.py` (`saved.resume == saved.node`). `.claude/context/devscene-flow-host.md` → `## Errors` makes a function-node park and its resume *"`host/call_failures.py`'s, shared by every driver"*. `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it"*. The restated predicate is correct today, so no observable failure follows; the risk is drift between the copies. The fix: have Task 14 add a public `self_park(graph, saved)` to `host/call_failures.py`, next to `answered_function_interrupt`, and call it from `engine_run._run_gates_resolved`. `planning_entry` and `setup_run` can adopt it later, or in the same task if the writer prefers. Moving it stays inside `host`, so no import contract changes.

## Incidental findings (not gating)
- Round 1's Should Fix 1 (the Run gates graph's real-graph agreement case placed outside `tests/test_core_agreement.py`, Task 11) was not touched in this round and still stands as a record.
