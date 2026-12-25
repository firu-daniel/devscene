### Task 4 — Let the unit loop's memory pass between two calls

**Goal:** What the per-entry loop remembers of the task in hand can be read out as JSON values and put back in a new process, and its commit can name a leave-out list. Without this, a task closed as `prohibited` by an earlier layer would be refused as having no work, because a fresh `UnitNotes` asks for some.

**Depends on:** Task 1. `commit-on-branch.sh --unit task` takes `--leave-out <file>`, a repo-relative path under the state directory of a NUL-separated list of paths that are neither staged nor counted.

**Where this task stops.** Every new argument has a default that keeps today's behaviour, and a headless run passes none of them. Task 6 passes them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/tests/test_commit_points.py`
- `devscene-flow-host/tests/test_entry_loop.py`
- `devscene-flow-host/tests/test_loop_prompts.py`

**Work:**

- [ ] `commit_unit(…, leave_out: str | None = None)` adds `--leave-out <leave_out>` when it is given, and is a `ValueError` for a unit other than `task`. Its docstring's call line gains the flag.
- [ ] `EntryLoopFunctions(…, leave_out: Callable[[], str | None] = …, picked: tuple[str, str] | None = None)`: `commit_entry` asks `leave_out` once, right before the call. `picked` is the entry an earlier call picked, so that *"is still [ ] after its commit: the entry never ticked"* also fires when the pick and the commit fell into two calls. A read-only property gives the present value.
- [ ] `UnitNotes.state() -> dict[str, object]` and `UnitNotes.restored(state)`: the clauses and whether the task may commit without work. `EntryLoopExecutor` offers the same pair for which clause it has kept for the open unit, the `dispositioned` / `already passing` one and the park-point one, so that *"One clause, one cause"* holds across calls.
- [ ] A state that is not what `state()` writes is a `ValueError` naming the wrong part. A JSON `true` is not a number.

**Deviations from plan:**

- **Assumption:** Neither `state()` carries a number, so the rule that a JSON `true` is not a number has nothing to apply to; the opposite mix-up, a number where a boolean belongs, is refused. `UnitNotes.generation` is left out because it counts within one instance alone, and a clause kept before a redo is left out of the executor's state. Reversible: the states have no stored readers yet.
- **Assumption:** `EntryLoopExecutor.restored(state)` is called on a built executor and answers a copy of it holding that state, because its constructor takes the call's own collaborators; `UnitNotes.restored(state)` is a class method. The notes are restored first. Reversible: Task 6 is the only caller.

**Verification:**

- `test_commit_points.py`: the argument vector with and without the flag, as literals.
- `test_entry_loop.py`: a restored `prohibited` layer commits without `--require-work`, a restored `implemented` one with it; the never-ticked failure with a restored `picked`; restored clauses close the progress line in their order.
- `test_loop_prompts.py`: two layers of one task in two executors, the second restored from the first, keep one clause as one executor does.
