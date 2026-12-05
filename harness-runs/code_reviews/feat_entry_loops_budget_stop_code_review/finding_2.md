### 2. `host/loop_exits.py`'s rule says every loop stop falls at `pick` after a commit, but a STOP or an undelivered halt can fall inside a unit

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`, module docstring → *Deliberately not covered*, the bullet "The partial commit: no loop exit makes one, every loop stop falling at `pick` after a commit."

**Problem.** The rule is half right. A PAUSE or a time stop does fall at `pick`. `UnitBoundary.seconds` (`host/entry_loop.py`) answers `None` for every set other than the lone `pick` call, so `FileRunSignals.pause_requested` says no inside a unit. Two other halts are not gated by the boundary rule:

- **STOP.** GraphScene's `clear_set` (`graphscene/src/graphscene/engine/safety.py`) asks `stop_requested` once per member of every set before PAUSE. A set flagged `atomicWithPredecessor`, the loop's `commit` included, *"skips PAUSE … never STOP"*. A STOP file dropped while a unit runs therefore halts before the next `implement`, `review`, `advance` or `commit` set, with that unit's work uncommitted.
- **Undelivered.** The undelivered breaker (`execute_set`, `UNDELIVERED_LIMIT`) halts on whichever pass reaches the limit, which can be any `implement` or `review` dispatch inside a unit.

In both cases `act_on_loop_exit` writes no partial commit. That part is correct. The next drive's `prepare_drive` restore removes the uncommitted work, and the walk starts at `pick`, so the unit re-runs whole. The task prompt accepts that cost for a crash or a kill. The docstring's stated reason is still false.

The reader who reaches the wrong answer is the implementer of each phase's own item (*"The `_ROW_RUNNERS` adapter that calls this function: each phase's own item"*, the same docstring). Read as written, the bullet says every loop exit leaves a clean tracked tree, so that wiring need not account for one that does not. It is a doc comment, so Should Fix.

**Fix.** In `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`'s module docstring, replace the bullet

```
- The partial commit: no loop exit makes one, every loop stop falling at `pick` after a commit.
```

with

```
- The partial commit: no loop exit makes one. A PAUSE or a time stop falls at `pick`, after a
  commit; a STOP (asked of every set, `commit` included) or an undelivered halt can fall inside a
  unit, and the next drive's restore (`host/drive_start.py` → `prepare_drive`) removes that
  unit's uncommitted work before the walk starts again at `pick`, so the unit re-runs whole.
```

This is a docstring edit and changes no behaviour. The fix edits no test file, so it runs none; the full suite runs in the Run gates phase.
