### Task 1 — Declare the function node's model types in GraphScene

**Goal:** Add the plain types and protocols that every later GraphScene task builds on, in `graphscene/src/graphscene/model/` only. They are the function node, its vocabulary declaration, the `Call` walk action, the `FunctionHost` protocol with the node contract, the `CallRun` row and `CallSink` protocol, the `BeforeCall` hook call and the `atomic_with_predecessor` flag. None of them joins a union yet.

**Where this task stops.** `FunctionNode` is not added to `Node` or `NodeKind`, `Call` is not added to `Action`, `"call"` is not added to `Awaiting`, and `BeforeCall` is not added to `HookCall`. Each union is joined by the task that makes its consumers handle the new member, so the whole-tree typecheck stays clean at every commit:

- `Node`, `NodeKind` and `FlowGraph.format_version` → Task 2.
- `Action` and `Awaiting` → Task 4.
- `HookCall` → Task 5.

Nothing is added to `__all__`: that is Task 6.

### Targets

- `graphscene/src/graphscene/model/flow_graph.py`
- `graphscene/src/graphscene/model/walk_actions.py`
- `graphscene/src/graphscene/model/execution.py`
- `graphscene/src/graphscene/model/run_control.py`
- `graphscene/src/graphscene/model/hooks.py`
- `graphscene/tests/model/test_walk_actions.py`, `graphscene/tests/model/test_execution.py`, `graphscene/tests/model/test_run_control.py`, `graphscene/tests/model/test_hooks.py`

**Work:**

- [ ] `flow_graph.py`. Add `FunctionDeclaration`, an empty frozen dataclass as `HookDeclaration` is. Add `Vocabulary.functions: Mapping[str, FunctionDeclaration] | None = None` as the last field. Add `FunctionNode`, frozen, with `kind: ClassVar[Literal["function"]] = "function"` and the fields `id: str`, `function: str`, `args: Mapping[str, str] | None`, `heartbeat: str | None`, `outcomes: Mapping[str, Edge]`, `skip: tuple[SkipEntry, ...] | None`, `before: tuple[str, ...] | None`, `after: tuple[str, ...] | None`, `atomic_with_predecessor: bool = False`, in that order. Add `atomic_with_predecessor: bool = False` as the last field of `DispatchNode`. Extend the module docstring:
  - `atomic_with_predecessor`, like `held`, is a `bool` that is `False` when absent.
  - `args` holds strings GraphScene stores and never reads, as `prompt_source` does.
- [ ] `walk_actions.py`. Add `Call`, frozen, with `kind: ClassVar[Literal["call"]] = "call"` and the fields `node: str`, `function: str`, `args: Mapping[str, str]`, `counters: Mapping[str, int]`, `closed_round: tuple[GateRecord, ...]`, `passed: tuple[Passage, ...]`. Give each a docstring field meaning:
  - `args` is a `MappingProxyType` over the node's `args`, or `{}` when it declares none.
  - `closed_round` is the closed round the call arrived with, which its outcome passes on to the node it routes to (the walk rule is Task 4's).
  - `passed` is the passages since the previous action, as `Dispatch.passed` is.
- [ ] `execution.py`. Add `FunctionHost(Protocol)` with `def provides(self, function: str) -> bool: ...` and `async def run(self, call: Call) -> NodeResult: ...`. Its docstring states the node contract generically, with no harness meaning:
  1. One effect: at most one change that outlives the call and that the host's restore does not undo; preparation a re-run overwrites is not an effect.
  2. Check before act: an effect already in place returns the outcome acting would have returned, or a distinct declared outcome where the graph must tell the cases apart.
  3. Repeatable.
  4. `infra` only when a retry is safe; `agent` for the step's own reported failure; never `undelivered`.
  5. Cancellable: on `CancelledError` it releases what it holds and re-raises.
  6. A wait is bounded by slicing: it returns a declared non-verdict outcome such as `pending` within one slice, and the graph loops it back.
  7. Inputs are named, not remembered: a call never touches the walk state.
  8. An exception out of `run` is a defect.
- [ ] `run_control.py` and `hooks.py`. Add the frozen `CallRun(node: str, function: str, attempt: int, max_attempts: int, result: NodeResult)` and `CallSink(Protocol)` with `def record_call(self, run: CallRun) -> None: ...`. Docstring: one row per call whose run returned a result; a call has no `Launch.seq` and no usage record. In `hooks.py` add `BeforeCall` with `kind: ClassVar[Literal["before_call"]] = "before_call"`, `call: Call` and `attempt: int`.
- [ ] Tests, one case per new type in the matching `graphscene/tests/model/` suite. Each asserts:
  - the type is frozen;
  - its `kind` is the class variable and not a field;
  - `FunctionNode().atomic_with_predecessor` and `DispatchNode().atomic_with_predecessor` default to `False`, and `Vocabulary.functions` to `None`;
  - a `FunctionHost` and a `CallSink` written as plain in-test classes satisfy the protocols structurally, as `walk_support.AnswerTable` does.

  Expected values are hand-written.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/model/test_walk_actions.py`, then the same for `tests/model/test_execution.py`, `tests/model/test_run_control.py` and `tests/model/test_hooks.py`, each passes.
- `Node`, `Action`, `Awaiting` and `HookCall` are unchanged by this task (grep the four aliases), so no module outside `model/` needs a change to type-check.
- The `FunctionHost` docstring names no DevScene word: no ledger, wrapper, commit, run mode or agent name.

**Deviations from plan:**

- `## Targets` lists no suite for `flow_graph.py`'s new types, and `graphscene/tests/model/` had no `test_flow_graph.py`, so the `FunctionDeclaration`, `FunctionNode`, `Vocabulary.functions` and `DispatchNode.atomic_with_predecessor` cases went into a new `graphscene/tests/model/test_flow_graph.py`, the matching suite under the layer's *Python test suite* naming row.
- `BeforeCall` is not a `HookCall` member yet (Task 5), so `test_hooks.py` asserts it frozen in its own case `test_before_call_is_frozen` rather than through the `HookCall`-typed `_EVERY_CALL` list; its `kind` joins `_KINDS`.
