### Task 3 — Check a function node's names, references and shape

**Goal:** Give a function node the loading checks a dispatch node has. Its function name must be declared under `vocabulary.functions`, its outcomes and skip predicates declared, its hooks declared, its edges' targets resolved, and an edge carrying a `prompt` into it refused, since a function node declares no prompts.

**Depends on:** Task 2. `FunctionNode` is now in `Node`, it is built from a format-6 graph with `function`, `args`, `heartbeat`, `outcomes`, `skip`, `before`, `after` and `atomic_with_predecessor`, and `Vocabulary.functions` is `Mapping[str, FunctionDeclaration] | None`. Task 2 also made `static_check._walked` and `_uncapped` walk a function node's edges and skips as a dispatch node's.

**Where this task stops.** It adds no static check for `atomicWithPredecessor`, such as "has one unflagged predecessor": the maintainer placed that with the commit-node branch. Listing the new fixtures in the root `package.json` → `validate:graphscene-schema` is Task 13's.

### Targets

- `graphscene/src/graphscene/engine/vocabulary.py`
- `graphscene/src/graphscene/engine/references.py`
- `graphscene/tests/fixtures/flow_graph/valid_function.json` (new)
- `graphscene/tests/fixtures/flow_graph/vocabulary_negative_undeclared_function.json` (new)
- `graphscene/tests/engine/test_vocabulary.py`, `graphscene/tests/engine/test_references.py`, `graphscene/tests/engine/test_static_check.py`, `graphscene/tests/test_flow_graph_schema.py`, `graphscene/tests/facade/test_loading.py`

**Work:**

- [ ] `vocabulary.py`. A function node's `function` must be a key of `vocabulary.functions`; an absent `vocabulary.functions` declares none. The violation is at `nodes.<id>.function`: `function '<name>' is not declared in vocabulary.functions`. Its outcomes, bindings, skip `when` names and `before`/`after` hook names are checked exactly as a dispatch node's. Document order within the node:
  1. outcomes;
  2. skip entries;
  3. the `function` name;
  4. `before`;
  5. `after`.

  Update the module docstring's rule and order.
- [ ] `references.py` → `reference_violations`. Check a function node's outcome edges and skip entries as `_dispatch` checks a dispatch node's. `_prompt_known` refuses an edge whose `prompt` targets a function node, because only a dispatch node declares `prompts`. Keep the existing reason text pattern for an undeclared prompt, and add nothing beyond what the target's kind forces.
- [ ] `valid_function.json`. Copy `valid_generic.json` and route one dispatch node's outcome through a function node. Give that node an `args` object, a `skip` entry, `atomicWithPredecessor: true`, a `done` outcome onward and an `error` → stop binding, and add its name under `vocabulary.functions`. Hand-write it so it passes schema, vocabulary and static. Register it in `_FIXTURE_NAMES` in `tests/test_flow_graph_schema.py`. Add a `tests/facade/test_loading.py` case loading it and asserting its function node's attributes, read off the fixture by hand.
- [ ] `vocabulary_negative_undeclared_function.json`. A schema-valid copy of `valid_function.json` whose function node names a function `vocabulary.functions` lacks. Give it its one expected `Violation` in `_NEGATIVES` in `tests/engine/test_vocabulary.py`, and its `_VOCABULARY_NEGATIVES` entry with that path in `tests/facade/test_loading.py`.
- [ ] Planted-graph cases, one per clause, each asserting the exact violation text:
  - `test_vocabulary.py`: an undeclared skip predicate on a function node, and an undeclared `after` hook on one;
  - `test_references.py`: a function node's edge to an unknown node, and a `prompt` edge into a function node;
  - `test_static_check.py`: a function node named as a round's gate, which check 8 refuses as "not a dispatch node"; and a function node in a cycle of uncapped fail edges, which check 3 finds.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/engine/test_vocabulary.py`, and the same for `tests/engine/test_references.py`, `tests/engine/test_static_check.py`, `tests/test_flow_graph_schema.py` and `tests/facade/test_loading.py`, each passes.
- `valid_function.json` loads through `load_graph_file` with no violation, and `vocabulary_negative_undeclared_function.json` is refused at stage `vocabulary` with exactly one violation, at `nodes.<id>.function`.

**Deviations from plan:**

- In `valid_function.json`, the function node `publish` sits on the review round's `approved` outcome (`review_round` → `publish` → `published`), not on a dispatch node's outcome. The plan asked for a dispatch node's outcome, but `valid_generic.json` has only two dispatch nodes. `draft` is the round's writer, so routing its `done` through a function node breaks check 9's writer clause (`round-fan-out: writer 'draft' … routes no outcome to the round`), and the function node's edge into the round breaks clause (v) (`static_check._stray_edges` / `_admitted`). `edit_check` is the round's gate, so clause (i) pins every verdict edge it has to the round. Either way the fixture would fail the static stage.
- `valid_function.json` declares a new outcome `error: {}` under `vocabulary.outcomes`, because the `error` → `<halt>` binding the plan asks for needs one.
- `references.py` → `_prompt_known` needed no code change, because it already refuses any target that is not a `DispatchNode`. Only the module docstring changed, to state the rule. `test_references.py` → `test_prompt_known_a_target_function_node_is_named` asserts it.
- `FunctionNode` is not public until Task 6, so the `test_loading.py` case narrows the node by ruling out the public `DispatchNode | RoundNode | TerminalNode`. That keeps the facade test's imports to `graphscene`'s public names only.
