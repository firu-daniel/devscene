### 3. `run_gates.py`'s docstring still says the row runner reads `G`'s mark to choose a hand-off target

**File:** `devscene-flow-host/src/devscene_flow_host/host/run_gates.py` (module docstring, *"Deliberately not covered:"*) — "which target a hand-off leaves to: the row runner's, which reads `G`'s mark after an `End`."

The branch removed both halves of that statement. `host/run_gates_run.py` → `_act` answers an `End` with `handed_off` and reads no ledger, and a hand-off has one target, `next: done`. An `End` with the entry still open is now a fault, raised by `host/engine_run.py`'s resolved check, as `run_gates_run.py`'s own docstring says. A maintainer who reads this module is sent to a ledger read that no longer exists.

**Fix:** replace the bullet

```
- The walk, its signals, its exits, the pause record, its dispatches, parks and answer pairs, and
  which target a hand-off leaves to: the row runner's, which reads `G`'s mark after an `End`.
```

with

```
- The walk, its signals, its exits, the pause record, its dispatches, parks and answer pairs: the
  row runner's.
- An `End` with the entry still open, which is a fault: `host/engine_run.py`'s.
```

This changes a docstring only, so it needs no test run.
