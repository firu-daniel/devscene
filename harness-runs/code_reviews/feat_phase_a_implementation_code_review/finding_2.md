### 2. `engine_run.py`'s header still credits the boundary time check to `run_planning` alone

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (module docstring, *"Deliberately not covered"*) — "The boundary time check is"

**The problem.** This branch adds `_run_loop_row` to `_ROW_RUNNERS`. A loop row's drive runs its own boundary time check: `run_entry_loop`'s signals carry a `TimeBudget` and a `UnitBoundary` (`devscene-flow-host/src/devscene_flow_host/host/loop_run.py`, module docstring, *"The signals carry a `TimeBudget` … and a `UnitBoundary`"*). This module's *"Deliberately not covered"* list still says only *"The boundary time check is `run_planning`'s, through its signals."* As a result, a reader of `engine_run.py`'s header looking for where the implementation row's time check lives is pointed at the planning runner only. This is a doc-comment correction and changes no behaviour.

**Fix.** In the module docstring's *"Deliberately not covered"* list, replace the two lines

```
- Pins, and rows still without a runner: each its own item. The boundary time check is
  `run_planning`'s, through its signals.
```

with

```
- Pins, and rows still without a runner: each its own item. The boundary time check is
  `run_planning`'s and `run_entry_loop`'s (`host/loop_run.py`), through their signals.
```

No test asserts this docstring, so no test file runs for this fix.
