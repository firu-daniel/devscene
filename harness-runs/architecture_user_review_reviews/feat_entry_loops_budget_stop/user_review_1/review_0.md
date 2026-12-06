# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`finding_1.md` — the new `redo` counter breaks an existing exact-counters assertion the finding does not tell the implementer to update** (outside this reviewer's lens: plan structure, so not gating here).
   Fix step 4 adds `REDO_COUNTER: {"cap": REDO_CAP}` to the canonical loop block in `devscene-flow-host/tests/entry_loop_graph.py`. GraphScene seeds every declared counter into the walk (`graphscene/src/graphscene/engine/transitions.py`: "counters={name: 0 for name in graph.counters}"), and a `Dispatch` carries the full mapping. `devscene-flow-host/tests/test_entry_loop_graph.py` → `test_no_counter_leaks_into_the_next_unit` asserts `[dict(d.counters) for d in implements] == [{"layer": 0, "iteration": 0}, …]`, so once the counter is added each dict also holds `"redo": 0` and the assertion fails. Fix step 5 edits that suite but names only new cases and the `test_prohibited_skips_review_and_still_commits` extension. Add a sub-step: update that expectation to carry `"redo": 0` in each dict, written as a literal.
