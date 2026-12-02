### Task 4 — Walk to a function node as a `Call` and save it in walk-state version 3

**Goal:** Make the walk arrive at a function node as a `Call` with `awaiting: "call"`, and record its outcome through `Walker.next`. The `Call` carries its closed round on to the next node. Save it in walk-state document version 3, so the step document, the state file and the `graphscene` command line all carry it.

**Depends on:** Task 1 and Task 2.

- Task 1 declared `Call(node: str, function: str, args: Mapping[str, str], counters: Mapping[str, int], closed_round: tuple[GateRecord, ...], passed: tuple[Passage, ...])` with `kind = "call"`, not yet in `Action`.
- Task 2 put `FunctionNode` in `Node`, made it load from a format-6 graph, and left `transitions.arrive` returning an interim `Refused` for it. This task replaces that refusal.

**Where this task stops.** Run mode does not yet execute a `Call`. `run_loop._drive` meets one and answers an interim `Refused`, so that its declared `-> RunExit` (`End | Stop | Interrupt | Halt | Refused`, `model/run_control.py`) still type-checks once `Call` joins `Action`. Running a call through a `FunctionHost`, and removing that interim refusal, is Task 5's. The flow host's step-mode pass-through is Task 11's.

### Targets

- `graphscene/src/graphscene/model/walk_actions.py` — `Action`.
- `graphscene/src/graphscene/model/walk_state.py` — `Awaiting`.
- `graphscene/src/graphscene/engine/transitions.py`
- `graphscene/src/graphscene/engine/walker.py`
- `graphscene/src/graphscene/engine/run_loop.py` — `_drive`, the interim refusal only.
- `graphscene/src/graphscene/adapters/walk_json.py`
- `graphscene/tests/engine/test_transitions.py`, `graphscene/tests/engine/test_walker.py`, `graphscene/tests/engine/test_run_loop.py`, `graphscene/tests/adapters/test_walk_json.py`, `graphscene/tests/facade/test_cli.py`
- `graphscene/tests/facade/test_walking.py` — an existing suite that pins the walk-state document's version.

**Work:**

- [ ] Model unions and the run loop's narrowing of them.
  - `Action` becomes `Dispatch | DispatchSet | Wait | Interrupt | Stop | End | Call`, and `Awaiting` gains `"call"`. Update both module docstrings' field meanings. A `Call` is pending with `awaiting` `call`.
  - `run_loop.py` → `_drive`. Right after the existing `if isinstance(step, Refused): return step`, and before `_take` runs, a `Call` step returns `Refused(f"node '{step.node}' is a function node, which run mode does not run yet")`. So the final `else: return step` branch is narrowed to `Interrupt | Stop | End` again, and `mypy` strict stays clean on `-> RunExit`. Nothing else in `run_loop.py` changes here: Task 5 replaces this refusal with the call's execution.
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
  - `test_walk_json.py`: a round-trip state whose `pending` is a `Call`, and a version-2 document refused. The suite's existing version pins move to 3: `test_the_document_is_indented_json_with_a_trailing_newline`'s `'{\n "version": 2,\n "flow": "plan",\n'` prefix, and the hand-written `_DOCUMENT`'s `"version": 2`, which `_planted` and the refusal cases build on. The `parse-failure` row of `_REFUSALS` (`'{"version": 2,'`) is truncated JSON whose expected text names only the column, so it stays as written.
  - `test_cli.py`: `next` over `valid_function.json` reaching the function node prints its call step document and exits `0`.
  - `test_run_loop.py`: a new case, `start_run` over a planted in-test graph whose entry routes to a function node `f` returns exactly `Refused("node 'f' is a function node, which run mode does not run yet")`, with no `Launch` row written for the call. Task 5 replaces this case.
  - `graphscene/tests/facade/test_walking.py` → `test_a_round_resumed_with_recorded_gates_dispatches_the_rest_and_joins`: the saved document's `assert saved["version"] == 2` becomes `assert saved["version"] == 3`. Nothing else in that case changes.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_transitions.py`, and the same for `tests/engine/test_walker.py`, `tests/engine/test_run_loop.py`, `tests/adapters/test_walk_json.py`, `tests/facade/test_cli.py` and `tests/facade/test_walking.py`, each passes. `tests/facade/test_walking.py` is a test file this task edits.
- `git grep -n -e '"version"\] == 2' -e '"version": 2' -- graphscene/tests` lists no hit outside the `parse-failure` row of `test_walk_json.py` → `_REFUSALS` and the version-2 refusal case this task adds.
- `git grep -n 'is a function node, which this walk does not run yet' -- graphscene/` lists nothing.

**Deviations from plan:**

- `test_walk_json.py` → `_REFUSALS`: the plan named only the two version pins and the `parse-failure` row. Two more rows depended on version 2. The `version-3` row (`_planted(version=3)` refused) would now decode, so it became the version-2 refusal case (`version-2`, *"version: unsupported version 2"*) plus a `version-4` row. The `version-float` row moved from `2.0` to `3.0`, so it still tests a float equal to the current version. The `awaiting-outside-literal` expected text gained `'call'`: *"expected one of 'dispatch', 'set', 'interrupt', 'call', 'done'"*.
- Cases added beyond the plan's list: `test_transitions.py` → `test_a_binding_taken_at_a_function_node_names_no_agent`; `test_walker.py` → `test_a_binding_at_a_call_carries_its_closed_round`, plus the node and detail refusals at a call inside `test_a_call_refuses_an_undeclared_outcome_another_node_and_a_detail`; `test_walk_json.py` → `test_a_call_encodes_its_fields_in_order_with_args_and_counters_in_key_order`. They cover the plan's own key-order and `take_binding` work items.
- Out of this layer's path and left unchanged: `.claude/context/graphscene.md` → `## The model and its wire forms` still says the walk-state document's top level carries `"version": 2`.
