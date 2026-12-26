### Task 8 — Take back a test fix's tick that no commit holds, on both routes

**Goal:** A task run killed between the tick of a test fix and the commit that should hold it does that fix again when it is continued, headless or typed.

**The gap.** `commit-on-branch.sh` ticks the finding in the test fix plan's index, then commits. Killed in between, the tick stays on disk. The next headless drive removes the fix's uncommitted work, reads the ticked index as complete, and runs the next round's gates without the fix. `host/engine_run.py` → `_reopen_loop_ticks` takes such ticks back for the rows of `LOOP_ROWS` only.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_reopen_loop_ticks` also runs `host/set_aside.py` → `reopen_index_ticks` over every index `list_fix_plan_indices(…, TASK_GATE_KEY)` names, as long as the ledger's `G` is open. It changes an index only when the one on disk differs from `HEAD`'s in ticks alone.
- [ ] A user-review round's test fix plans, whose gate key differs, are not touched, and neither is the `user_review` engine, which has `unfinished_gate_fix` for this.
- [ ] The ledger's tick of `G` is not taken back: the pass it records stands, and the setup row commits the ledger as it is on disk.
- [ ] Module docstring: the paragraph on a `task` drive that takes ticks back names the test fix plans, the condition on `G`, and the reason `G` itself stays.

**Verification:**

- `test_engine_run.py`: a headless drive over a ticked index that `HEAD` holds open finds it `[ ]` again before the graph-change gate; two ticks of which `HEAD` holds one; an index with another change left as it is; `G` resolved, with the index left as it is; a round's index of the user-review key left as it is; a typed fresh drive doing the same.
- A drive killed that way and continued headless hands the same finding to an implementer again. Task 12 proves this end to end, with a real kill.
