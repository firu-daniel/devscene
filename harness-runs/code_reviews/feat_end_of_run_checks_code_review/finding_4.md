### 4. `docs/config.md` leaves the unreadable check list out of the parks it lists

**File:** `docs/config.md` → **What an `endOfRunChecks` entry's scripts must do.** — "The run parks, with a question naming the check, when:"

**Problem.** The list gives three causes: a check that still fails, a script that cannot be run, and fixes that cannot be committed. The step has a fourth. When the main checkout's `endOfRunChecks` cannot be read, because it is not an array or an entry is malformed, the run parks with a question titled `End-of-run check endOfRunChecks could not be run` (`devscene-flow-host/src/devscene_flow_host/host/end_of_run_parks.py` → `unreadable_list_park`). `docs/flow-graph-walker.md` and `devscene-flow-host/README.md` both name this park. This page, which documents the setting, does not.

**Why Should Fix.** The page describes the behaviour incompletely, but nothing it tells the reader to do fails.

**Fix.** Add a fourth bullet after "the fixes cannot be committed.", and end that bullet with a semicolon:

```markdown
- the fixes cannot be committed;
- the main checkout's `endOfRunChecks` cannot be read, because it is not an array or an entry is malformed; the question then names `endOfRunChecks` in place of a check.
```
