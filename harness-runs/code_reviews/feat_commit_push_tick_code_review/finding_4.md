### 4. The flow-host README's `## Where a planning walk enters` still describes the entry decision this branch changed

**File:** `devscene-flow-host/README.md` → `## Where a planning walk enters` — "`P1` `x` with `P2` resolved, `convergence`"

This branch changed `decide_planning_entry` in three ways (`host/planning_entry.py`):

- it takes `discard_walk`, and with it continues no saved step;
- with `P1` `x` and `P2` resolved, it now starts at `commit_task_plan` (`CONVERGENCE_COMMITS_ENTRY`), whose `--flip P3` closes planning;
- `run_planning` now asks it after `prepare_drive`, not right after the counter reset.

The README section still lists `convergence` as that entry, says nothing of `discard_walk`, and closes with "`run_planning` … asks it once per drive, after resetting the dispatch counter". Step 2 also omits the function-node origin that `_writer_pairs` drops, which the module docstring states. A maintainer working from this section reasons about the wrong entry node and misses the restore's effect on the saved walk.

**Fix:** edit `devscene-flow-host/README.md` → `## Where a planning walk enters`:

1. Step 2: after "minus a `Phase G` origin and a prompt-injection screen origin", add "and a function-node origin (`host/call_failures.py` → `function_origin`)".
2. Step 3: at its start, add "With `discard_walk` — the drive start's restore changed the run copy — no saved step is continued and the walk starts as in step 4. Otherwise a saved `Call` is `ContinueWalk` with `outcome=None`, and a saved `Interrupt` at a function node whose park is answered is `ContinueWalk` with its `resume_outcome`."
3. Step 4: replace "`P1` `x` with `P2` resolved, `convergence`" with "`P1` `x` with `P2` resolved, `commit_task_plan`, whose `--flip P3` closes planning".
4. The closing paragraph: replace "asks it once per drive, after resetting the dispatch counter" with "asks it once per drive, after resetting the dispatch counter and running the drive start (`host/drive_start.py` → `prepare_drive`), passing its `discard_walk`".

This is a documentation-only change, so no test runs for it.
