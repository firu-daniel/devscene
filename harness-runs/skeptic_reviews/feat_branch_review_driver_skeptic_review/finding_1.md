### 1. `META_COUNTER` names a counter that no graph declares, and nothing reads it

**Site:** `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` → the module constant `META_COUNTER: Final = "meta"` (near line 151, between `META_FLIP_NODE` and `REVIEW_ASK_BINDING`).

**Class:** Wrong behaviour (check 1: new code unwired, dead or orphaned)
**Failure:** The branch adds a public constant that nothing reads. It names a `meta` counter that `task_branch_review.graph.json` does not declare: the meta-review loop counts on `iteration`. A reader who takes the constant at its word looks for, or keys a heartbeat or cap on, a counter that does not exist.

**Problem.** The branch adds `META_COUNTER: Final = "meta"` beside the other new node and outcome names. Nothing uses it:

- `grep -rn "META_COUNTER" devscene-flow-host/ docs/ cli/` returns the definition only. No module under `src/` and no test imports it.
- `cli/templates/scripts/flows/task_branch_review.graph.json` → `"counters"` declares `layer`, `iteration` and `redo` only. The `meta` node's `FAIL` edge increments `iteration` (`"increment": "iteration"`), and its `PASS` edge resets `iteration`.
- `host/loop_prompts.py` → `EntryLoopExecutor._heartbeat` reads `dispatch.counters.get(ITERATION_COUNTER, 0)`, not `META_COUNTER`. The `docs/flow-graph-walker.md` → `### Phases B and C — the branch review row` bullet says the loop runs "under the `iteration` counter's cap of 5".

So the constant is dead, and its name says a separate `meta` counter caps the meta-review loop. There is no such counter. The code review's Pass 0 said every new public name "has a caller outside its defining file, so there is no dead symbol". This one has no caller at all.

**Fix.**
- [ ] Delete the line `META_COUNTER: Final = "meta"` from `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`. Change nothing else: no import, docstring or test names it.
