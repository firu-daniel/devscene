# devscene-flow-host review — 1. A resumed `commit` park can tick a loop unit `[x]` with none of its work committed — iteration 0

## Should Fix
1. **No test covers resetting the clause memory when the unit is redone** — `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._note`) — "unit = (entry.word, entry.id, self._notes.generation)"
   Fix 3 changes the executor's one-clause memory so a redo of the same unit starts clean: the key now includes `UnitNotes.generation`. No test exercises this. `grep` over `devscene-flow-host/tests/` finds `generation` nowhere, and `begin_unit` / `report_implemented` only in `tests/test_entry_loop.py`, which tests `UnitNotes` on its own and never the executor. It matters in this case: within one drive, layer 1 returns `implemented` and layer 2 returns `prohibited` with a cause, so the `dispositioned:` clause is recorded. The commit is then refused with `no_work`, `pick` calls `begin_unit` (which clears the clauses), and the redo's layer 2 returns `prohibited` again. Without the generation in the key, `_note` sees `self._clause` already set for `(word, id)` and returns without adding, so the landed commit's progress line loses its `dispositioned:` clause. If the generation were dropped from the key, the suite would still pass. The executor's own call to `report_implemented` on `Completed("implemented")` is likewise only covered indirectly, through the `--require-work` argv in `tests/test_entry_loop_graph.py` and `tests/test_loop_run.py`.
   This was confirmed by reading only. The probe route (`bash scripts/python-service.sh --package devscene-flow-host test …`) was refused by the tool layer in this session, so the suite, lint and typecheck were not run by this reviewer.
   **Fix:** In `tests/test_loop_prompts.py`, add a case that drives an `EntryLoopExecutor` over one `UnitNotes` through these steps:
   1. `begin_unit()`, then a `prohibited` implementer return carrying cause `first`.
   2. `drain()`, then `begin_unit()` again.
   3. A `prohibited` return for the same entry carrying cause `second`.
   4. Assert `drain() == ("dispositioned: second",)`.
   Add a second case: an `implemented` return through the executor flips `UnitNotes.require_work` from `False` to `True`. Extend the suite's header rule to name both.
