### Task 4 — Walk to a function node as a `Call` and save it in walk-state version 3

**Goal:** Make the walk arrive at a function node as a `Call` with `awaiting: "call"`, and record its outcome through `Walker.next`. The `Call` carries its closed round on to the next node. Save it in walk-state document version 3, so the step document, the state file and the `graphscene` command line all carry it.

**Depends on:** Task 1 and Task 2.

- Task 1 declared `Call(node: str, function: str, args: Mapping[str, str], counters: Mapping[str, int], closed_round: tuple[GateRecord, ...], passed: tuple[Passage, ...])` with `kind = "call"`, not yet in `Action`.
- Task 2 put `FunctionNode` in `Node`, made it load from a format-6 graph, and left `transitions.arrive` returning an interim `Refused` for it. This task replaces that refusal.

**Where this task stops.** Run mode does not yet execute a `Call`. `run_loop._drive` returns a step it does not dispatch, and running a call through a `FunctionHost` is Task 5's. The flow host's step-mode pass-through is Task 11's.

### Targets

- `graphscene/src/graphscene/model/walk_actions.py` — `Action`.
- `graphscene/src/graphscene/model/walk_state.py` — `Awaiting`.
- `graphscene/src/graphscene/engine/transitions.py`
- `graphscene/src/graphscene/engine/walker.py`
- `graphscene/src/graphscene/adapters/walk_json.py`
- `graphscene/tests/engine/test_transitions.py`, `graphscene/tests/engine/test_walker.py`, `graphscene/tests/adapters/test_walk_json.py`, `graphscene/tests/facade/test_cli.py`

**Work:**

- [ ] Model unions. `Action` becomes `Dispatch | DispatchSet | Wait | Interrupt | Stop | End | Call`, and `Awaiting` gains `"call"`. Update both module docstrings' field meanings. A `Call` is pending with `awaiting` `call`.
- [ ] `transitions.py`:
  - `arrive` on a `FunctionNode` asks its `skip` entries as it asks a dispatch node's, and `_taken_skip` takes `DispatchNode | FunctionNode`. With no skip taken, it settles `Call(node, function, args or {}, counters, closed_round, passed)` with `awaiting "call"`.
  - `take_binding` gives `agent=None` for a function node, as it does for a round.
  - Remove Task 2's interim refusal.
  - The docstring rule gains: *a call is transparent to the closed round — the `closed_round` it arrived with is passed to the node its outcome routes to.*
- [ ] `walker.py` → `_step` for a pending `Call`:
  - A `node` other than the pending one is refused as today, and so is a `detail`, with the existing texts.
  - The outcome must be one the function node declares: `outcome '<o>' is not declared by node '<id>'`.
  - Every edge, route or binding, is followed with `closed_round=pending.closed_round`. So a round's records reach the next dispatch through any number of calls.
  - Update the docstring rule.
- [ ] `walk_json.py`:
  - `_VERSION` becomes 3, and the module docstring says version 3.
  - A `call` action encodes `{"kind", "node", "function", "args", "counters", "closed_round", "passed"}` in that order. `args` and `counters` are JSON objects in key order.
  - The decoder admits `call` among the action kinds, and `"call"` in `_AWAITING`.
  - A version-2 document is refused, never migrated, with the existing version refusal text.
- [ ] Tests, expected values written from the planted graph:
  - `test_transitions.py`: arriving at a function node gives a `Call` carrying the node's `args` (`{}` when it declares none), its counters, `passed` and the closed round; and a taken skip on it moves on with its `SkipPassage`.
  - `test_walker.py`: a round that fails into a function node, then a dispatch, hands the dispatch the round's `closed_round`; an undeclared outcome at a call is refused with its exact text; `current` re-returns the saved `Call`.
  - `test_walk_json.py`: a round-trip state whose `pending` is a `Call`, and a version-2 document refused.
  - `test_cli.py`: `next` over `valid_function.json` reaching the function node prints its call step document and exits `0`.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_transitions.py`, and the same for `tests/engine/test_walker.py`, `tests/adapters/test_walk_json.py` and `tests/facade/test_cli.py`, each passes.
- `git grep -n 'is a function node, which this walk does not run yet' -- graphscene/` lists nothing.
