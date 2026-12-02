### Task 5 — Run a `Call` through a `FunctionHost` in run mode

**Goal:** Run a function node in run mode through the same path a dispatch takes. `execute_set` runs it through the caller's `FunctionHost`, `AttemptBook` settles it, `Walker.next` records it, its hooks run, and its outcome routes. STOP is asked before it. PAUSE is asked unless its node is flagged `atomicWithPredecessor`. It spends no dispatch counter and no dispatch cap, and writes a `CallRun` row.

**Depends on:** Task 1 and Task 4.

- Task 1 declared these:
  - `FunctionHost` (`provides(function: str) -> bool`, `async run(call: Call) -> NodeResult`);
  - `CallRun(node, function, attempt, max_attempts, result)`;
  - `CallSink` (`record_call(run: CallRun) -> None`);
  - `BeforeCall(call: Call, attempt: int)`, with `kind = "before_call"`, not yet in `HookCall`;
  - `atomic_with_predecessor: bool` on `DispatchNode` and `FunctionNode`.
- Task 4 made a `Call` an `Action` that the walk returns with `awaiting: "call"`, and that `Walker.next(outcome, node)` records. It left `run_loop._drive` returning an interim `Refused("node '<id>' is a function node, which run mode does not run yet")` for a `Call` step, with one `test_run_loop.py` case asserting it. This task replaces both.

**Interface this task produces, consumed by Task 9:**

```python
async def start_run(walker, executor, *, signals, counter, sink, limits, failure_outcome,
                    undelivered_limit=3, entry=None, resume=None, hooks=None,
                    functions: FunctionHost | None = None, call_sink: CallSink | None = None) -> RunExit
async def continue_run(walker, executor, *, signals, counter, sink, limits, failure_outcome,
                       undelivered_limit=3, outcome=None, hooks=None,
                       functions: FunctionHost | None = None, call_sink: CallSink | None = None) -> RunExit
```

### Targets

- `graphscene/src/graphscene/model/hooks.py` — `HookCall`.
- `graphscene/src/graphscene/engine/safety.py`
- `graphscene/src/graphscene/engine/set_execution.py`
- `graphscene/src/graphscene/engine/run_loop.py`
- `graphscene/tests/engine/test_safety.py`, `graphscene/tests/engine/test_set_execution.py`, `graphscene/tests/engine/test_run_loop.py`

**Work:**

- [ ] `safety.py` → `clear_set(members: Sequence[Dispatch | Call], signals, counter, limits, *, pause_exempt: bool = False)`. Asking order:
  1. `stop_requested` once per member, as today;
  2. `pause_requested` once, unless `pause_exempt`;
  3. the cap, with only the `Dispatch` members counted as `n`, and skipped when there are none.

  The `Halt` detail texts are unchanged.
- [ ] `set_execution.py` → `execute_set` takes `Sequence[Dispatch | Call]` plus `functions: FunctionHost | None = None`, `call_sink: CallSink | None = None`, `before_call: Callable[[BeforeCall], Awaitable[None]] | None = None` and `pause_exempt: bool = False`. A `Call` member is run like a dispatch, with these differences:
  - It takes no `counter.increment()`. Its attempt comes from `AttemptBook.attempt(node)`.
  - `before_call(BeforeCall(call, attempt))` is awaited first, then `functions.run(call)` under `run_timeout_seconds`.
  - It writes `CallRun(node, function, attempt, max_attempts, result)` to `call_sink` when one is given, and no `Launch` row.
  - It is settled by `AttemptBook.settle`.
  - A `Failed("undelivered")` from a call raises `ValueError("function '<function>' at node '<node>' returned an undelivered failure, which a call never returns")` as a defect, after the outstanding runs are cancelled.

  Update the docstring rules.
- [ ] `run_loop.py`:
  - **New parameters.** `start_run` and `continue_run` take `functions` and `call_sink`, as in the interface above.
  - **Binding check.** `_refuse_unprovided` checks hooks first, then every name in `vocabulary.functions` in key order, with the store unread. The two refusals are `the graph names function '<name>' and no function host was given` and `the graph names function '<name>', which the function host does not provide`.
  - **Running a call.** Task 4's interim refusal in `_drive` is removed. A `Call` step runs as a set of one. `pause_exempt` is the node's `atomic_with_predecessor`. A lone `Dispatch` is exempt the same way. A `DispatchSet` is exempt only when every gate is flagged.
  - **Recording.** The call is recorded as `(outcome, node)` with no detail. A function node's `after` hooks run with `AfterDispatch(record, step)`, and its `before` hooks run through `before_call` once per attempt.
  - **Hook call types.** `HookCall` gains `BeforeCall`. Update the `hooks.py` rule: a function node takes `before` (`BeforeCall`) and `after` (`AfterDispatch`).
- [ ] Tests, a planted in-test `FunctionHost` and `CallSink` per case, limits with `backoff_seconds=0`:
  - `test_safety.py`: a flagged lone member is not halted by PAUSE but is halted by STOP; a set of calls is never cap-halted.
  - `test_set_execution.py`: a call takes no `seq`, leaves `counter.total()` unchanged, and writes one `CallRun`; `Failed("infra")` retries; `Failed("agent")` is recorded as `failure_outcome` at once; `undelivered` raises the exact `ValueError`.
  - `test_run_loop.py`: a graph naming a function with no host, and with a host refusing it, each raise their exact text with the store unwritten. A walk through a flagged function node with PAUSE raised halts at the next unflagged node, not before the call. A function node's `after` hook runs with its record. A round that fails into a function node, then a dispatch, hands the dispatch the closed round's records. Task 4's interim-refusal case is replaced by a case that runs the same function node through the planted host to its routed step.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_safety.py`, and the same for `tests/engine/test_set_execution.py` and `tests/engine/test_run_loop.py`, each passes.
- `git grep -n 'which run mode does not run yet' -- graphscene/` lists nothing.
- A run over a graph naming no function behaves as before: `functions` and `call_sink` default to `None`, and the existing cases in the three suites pass unchanged.
