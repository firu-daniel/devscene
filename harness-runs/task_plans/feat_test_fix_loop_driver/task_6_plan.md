### Task 6 — Route the `implement` dispatch to the fix loop in `host/gates_dispatch.py`

**Goal:** Let the Run gates row's prompt builder and executor accept the graph's `implement` node and pass it to the fix loop, leaving the `write`, `revise` and `arch` dispatches as they are.

**Depends on:** Task 1, whose graph carries the dispatch node `implement` (`layer-implementer`, no `promptSource`), and Task 4, whose `GateFixLoop` offers `prompt(dispatch) -> str` and `executor(inner, documents) -> Executor`.

**Where this task stops.** It builds no implementer prompt and reads no implementer return: both are the loop's. Task 8 passes `fix_prompt` and `fix` in from `host/run_gates_run.py`. Both default to `None` so that its existing constructor calls, which this task does not edit, still type-check.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py`
- `devscene-flow-host/tests/test_gates_dispatch.py`

**Work:**

- [ ] **The builder.** Add `IMPLEMENT_NODE: Final = "implement"`. `GatesPromptBuilder` takes a keyword `fix_prompt: Callable[[Dispatch], str] | None = None`. Construction never tests it and skips `IMPLEMENT_NODE`, which declares no `promptSource`, and still refuses any other node outside `write`, `revise` and `arch`. `__call__` returns `fix_prompt(dispatch)` for `IMPLEMENT_NODE` before anything else, so the retry cache, which belongs to the other three, never sees it. Without a `fix_prompt` that call is `ValueError("GatesPromptBuilder: no fix_prompt was given for dispatch node 'implement'")`.
- [ ] **The executor.** `GatesExecutor` takes a keyword `fix: Executor | None = None`. Without one, `run` on `IMPLEMENT_NODE` is `ValueError("GatesExecutor: no fix executor was given for dispatch node 'implement'")`, with nothing narrated or dispatched. With one, `run` returns `await fix.run(dispatch)` for `IMPLEMENT_NODE` before it narrates, because the loop's executor prints its own heartbeat, `[G · Item <N> · <layer> · iter <i>] → layer-implementer`. The graph's `heartbeat` for that node is never narrated.
- [ ] **The docstring.** State both routes, and the two refusals without a callable, under *"The rule:"*.
- [ ] **`tests/test_gates_dispatch.py`.** Pass the new arguments in the existing helpers. Add: an `implement` dispatch returns the injected prompt and runs the injected executor, narrating nothing itself and never reaching the inner executor; a builder and an executor built without `fix_prompt` and `fix` each refuse an `implement` dispatch with the message above; a graph with a fourth unknown dispatch node is still refused by name; a `write` dispatch before and after an `implement` one still gets its own text.

**Deviations from plan:** The plan adds `IMPLEMENT_NODE: Final = "implement"` here, but `host/fix_loop.py` already owns that constant, and the layer's conventions (`## Shared code and constants`) have another module import a literal from its owner. `host/gates_dispatch.py` re-exports it (`import IMPLEMENT_NODE as IMPLEMENT_NODE`), so Task 10's `gates_dispatch.IMPLEMENT_NODE` still resolves under `mypy` `strict`.

**Verification:**

- `tests/test_gates_dispatch.py` passes.
- The configured type check passes with `host/run_gates_run.py` unedited.
- The expected prompts of the existing `write`, `revise` and `arch` cases are unchanged in the diff.
