### 2. `ScreenFunctions`' docstring says a docs-engine cycle "ends only at the dispatch cap", but the setup drive sets no dispatch cap

**File:** `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py` (the module docstring's `Deliberately not covered:` list): "and the cycle ends only at the dispatch cap"

Code review finding 2 added this bullet to warn whoever builds the docs engine's setup row. The bullet says an engine with no `SCREEN_ENTRIES` row re-lists the same file as `screen` on every pass, "and the cycle ends only at the dispatch cap". There is no dispatch cap:

- `host/setup_run.py` → `run_setup` passes `limits = planning_limits()`.
- `host/run_control.py` → `planning_limits` returns `ExecutionLimits(..., dispatch_cap=None, ...)`, and its docstring says "It sets no dispatch cap: the driver has no session-wide cap".
- GraphScene's `clear_set` checks the cap only "if cap is not None" (`graphscene/src/graphscene/engine/safety.py`).
- `task_setup.graph.json` declares `"counters": {}`, so no graph iteration cap applies to the cycle either.

The bullet therefore understates the hazard it was written to flag. That reader is the implementer of the docs engine's setup row. They read "ends only at the dispatch cap" and conclude the cost of reusing `task_setup`'s cycle is bounded. In fact the drive re-dispatches `prompt-injection-reviewer`, a paid session, with no limit. (The error comes from code review finding 2's own text, "until `planning_limits()`'s dispatch cap stops it".)

This is a code comment, so it is Should Fix: no step fails today, because no docs setup row exists on this branch.

**Fix.** In `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`, in that bullet, replace

```
  and the cycle ends only at the dispatch cap. Such an engine's setup row needs its own exit from
  the cycle; `task_setup`'s graph is built for the `task` engine.
```

with

```
  and the cycle never ends: `planning_limits()` sets no dispatch cap and the graph declares no
  counter, so each pass dispatches the reviewer again. Such an engine's setup row needs its own
  exit from the cycle; `task_setup`'s graph is built for the `task` engine.
```

This edit is confined to a docstring. It creates and edits no test file, so the fix runs no test file of its own.
