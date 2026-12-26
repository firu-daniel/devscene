### Task 6 — Pass the gates' memory between two calls

**Goal:** What a headless drive remembers in memory between two agents of a gate round can be saved as JSON at the end of a call and put back in the next, so a typed run builds the same prompts.

**Where this task stops.** Each class gets its state and its restore. Task 7 collects them into the terminal record's row state. Outside a typed run nothing calls the new methods, and nothing changes.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py`
- `devscene-flow-host/tests/test_gates_dispatch.py`
- `devscene-flow-host/tests/test_fix_loop.py`

**Work:**

- [ ] `GatesMemory.state()` and `GatesMemory.restored(state)` carry the findings file a revision reads. The questions and the blocker are read by the park of the call that took the return, so they are not carried.
- [ ] `GatesPromptBuilder.state()` and a `restored` form carry the last prompt with its node, its counters, its round and its arm. A retried agent then gets the same text in a later call as in the same drive. Without it a reviewer that failed after it wrote its file would be sent the next free review number.
- [ ] `GatesExecutor` takes an optional `heartbeat: Callable[[str], None]`, by default its `narrate`, for the line of its three nodes. `GateFixLoop.executor` takes the same and passes it to each `EntryLoopExecutor`. In a typed run the line is printed with the agent and not as a note.
- [ ] `GateFixLoop` takes `leave_out` and passes it to each round's `EntryLoopFunctions`. `GateFixLoop.state()` and `restored(state)` carry the round, the picked entry, `UnitNotes.state` and the `EntryLoopExecutor.state` of that round. A state of another round than the tree's is dropped but for the notes' shape check.
- [ ] A value none of these writes is a `ValueError` that names the wrong part, as `ReviewAnswers.restored` does.

**Verification:**

- For each class: a round trip through `json.dumps` and `json.loads`; each malformed shape with its exact message.
- `test_gates_dispatch.py`: a reviewer that failed after writing `review_0.md` gets the same prompt from a restored builder; a revision's prompt from a restored memory equals the one of the same drive, byte for byte.
- `test_fix_loop.py`: a fix with two layers, restored between them, commits with the clause the first layer returned; an entry picked before the restore and never ticked is refused as in one drive.
- Every existing case of both files passes unchanged.

**Deviations from plan:**

- `host/loop_prompts.py`, not among the targets, changes too: `_state_unit` is now the public `state_unit`, so `fix_loop.py` decodes the picked entry with it instead of a further copy.
- A malformed `EntryLoopExecutor.state` in the fix loop's state is refused by `GateFixLoop.executor`, not by `GateFixLoop.restored`, because only an executor can decode it. Task 7 words both as `BAD_ROW_STATE`.
- **Assumption:** `GateFixLoop.restored` lets the `RecordError` of an index it cannot read propagate, as `resolve_gate_round` does; reversible, since nothing calls it before Task 7.
