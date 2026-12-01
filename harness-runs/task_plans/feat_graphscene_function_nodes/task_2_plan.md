### Task 2 — Load a format-6 graph that declares function nodes

**Goal:** Make GraphScene's schema and builder accept a format-6 graph with `function` nodes, `vocabulary.functions` and the `atomicWithPredecessor` flag, and build it into the model types Task 1 declared. Then raise every committed GraphScene graph to format 6.

**Depends on:** Task 1. It declared `FunctionNode` with `id`, `function`, `args`, `heartbeat`, `outcomes`, `skip`, `before`, `after` and `atomic_with_predecessor` (default `False`). It also declared `FunctionDeclaration`, `Vocabulary.functions` (default `None`) and `DispatchNode.atomic_with_predecessor` (default `False`), and joined none of them into a union.

**Where this task stops.** A function node now loads through the schema and the build. Two things it is not yet:

- **Checked semantically.** Its function name declared, its skip predicates, a prompt on an edge into it: Task 3.
- **Walked.** `engine/transitions.py` → `arrive` returns `Refused("node '<id>' is a function node, which this walk does not run yet")` for it. That line is an interim refusal which Task 4 replaces with the `Call` arrival.

The root `package.json` listing of any new fixture is the catch-all layer's, Task 13.

### Targets

- `graphscene/src/graphscene/model/flow_graph.py` — `NodeKind`, `Node`, `FlowGraph.format_version`.
- `graphscene/src/graphscene/schemas/flow-graph.schema.json`
- `graphscene/src/graphscene/adapters/builder.py`
- `graphscene/src/graphscene/engine/static_check.py` — `_walked`, `_uncapped` (typing and the walked edge set).
- `graphscene/src/graphscene/engine/transitions.py` — the interim refusal only.
- Every committed graph under `graphscene/tests/` (the 23 JSON files in `graphscene/tests/fixtures/flow_graph/` and the planted graphs in the test modules that spell `"formatVersion": 5`).
- `graphscene/tests/fixtures/flow_graph/schema_negative_function_without_function.json` (new).
- `graphscene/tests/test_flow_graph_schema.py`, `graphscene/tests/adapters/test_builder.py`, `graphscene/tests/adapters/test_schema.py`, `graphscene/tests/facade/test_loading.py`

**Work:**

- [ ] `flow_graph.py` and the schema:
  - Join the node type: `NodeKind` becomes `Literal["dispatch", "round", "terminal", "function"]`, `Node` gains `FunctionNode`, and `FlowGraph.format_version` becomes `Literal[6]`.
  - Version and description: `formatVersion` becomes `const: 6`, and the top-level description says format 6.
  - `vocabulary.functions`: an object of empty objects, keyed by identifier, as `vocabulary.hooks` is.
  - `nodeKind`: an enum with `function` added, and the function kind gets its own `if`/`then` branch, so an unlisted kind no longer falls into the dispatch-node rules.
  - `functionNode` definition, `additionalProperties: false`. It requires `kind`, `function` and `outcomes`. It allows optional `args` (an object of string values), `heartbeat` (a non-empty string), `skip`, `before` and `after`, shaped as on a dispatch node, and `atomicWithPredecessor` (`const: true`).
  - `dispatchNode` gains the same optional `atomicWithPredecessor`.
  - Any new `pattern` uses only constructs `_ecma_pattern` translates.
- [ ] `builder.py`:
  - Build `FunctionNode`, `Vocabulary.functions` (`None` when absent) and `atomic_with_predecessor` on both kinds (`False` when absent, as `held`). `atomicWithPredecessor` maps to `atomic_with_predecessor` per the snake_case rule.
  - `args` becomes a `MappingProxyType` over a fresh `dict`.
  - A shape the schema would refuse still raises `TypeError` naming the dotted path.
  - Update the module docstring's *Absent keys* and *Attribute names*.
- [ ] `static_check.py` → `_walked` and `_uncapped`: a function node contributes its route edges, its binding edges' `resume` and its skips' `to`, exactly as a dispatch node does, and never a fan-out. Check 8's existing "is not a dispatch node" clauses already refuse a function node as a gate or a writer; leave their text. Add the interim refusal in `transitions.py` → `arrive` (see *Where this task stops*).
- [ ] Fixtures:
  - Raise `formatVersion` from 5 to 6 in every committed graph and planted graph under `graphscene/tests/`, and nowhere else.
  - Add `schema_negative_function_without_function.json`, a copy of `valid_generic.json` with one node turned into `{"kind": "function", "outcomes": {…}}` and no `function` key. Give it its `_FIXTURE_NAMES` entry in `tests/test_flow_graph_schema.py`, and its `_SCHEMA_NEGATIVES` entry with the path of its one change in `tests/facade/test_loading.py`.
- [ ] Tests, expected values hand-written from the fixture. In `test_builder.py`:
  - a planted graph with a function node lands every key on its snake_case attribute, `args` and `atomicWithPredecessor` included;
  - an absent `args`, `heartbeat`, `skip`, `before` and `after` are `None`, and an absent flag is `False`;
  - a dispatch node's flag builds.

  In `test_schema.py`: the function-node branch admits the full shape and refuses an unknown key and an `atomicWithPredecessor: false`. A format-5 graph is refused at the schema stage.

**Verification:**

- `bash scripts/python-service.sh --package graphscene test tests/adapters/test_builder.py`, and the same for `tests/adapters/test_schema.py`, `tests/test_flow_graph_schema.py` and `tests/facade/test_loading.py`, each passes.
- `git grep -n '"formatVersion": 5' -- graphscene/` lists nothing.
- This plan's author checked by reading that `devscene-flow-host` reads node attributes only behind `isinstance(…, DispatchNode)` or `isinstance(…, RoundNode)`. So the widened `Node` is expected to type-check there under `commands.typecheck`. A flow-host error it reports is outside this task's layer: record it as an evidence downgrade naming the module, never an edit outside `graphscene/`.

**Deviations from plan:**

- Prose that called the graph format 5 was moved to format 6 at sites `## Targets` does not list, because after this task it would be false: the module docstrings of `graphscene/src/graphscene/adapters/schema.py`, `engine/references.py`, `engine/vocabulary.py` and `facade/loading.py`; `graphscene/README.md` (the opening paragraph and the schema's `## What it is` row); and the opening docstrings of `graphscene/tests/engine/test_references.py`, `tests/engine/test_static_check.py`, `tests/facade/test_run_mode.py` and `tests/test_flow_graph_schema.py`. `.claude/context/graphscene.md` still says *format-5* in two places; it is the catch-all layer's and was not edited.
- `tests/test_flow_graph_schema.py` → `test_the_schema_parses_as_format_5` was renamed `test_the_schema_parses_as_format_6` and asserts `const == 6`, and `test_node_kinds_stay_a_closed_engine_enum` now expects `function` in the enum; both asserted the old values and would fail otherwise.
- `test_builder.py` → `test_the_top_level_keys_mirror_the_fixture` asserts `format_version == 6`, the fixture's raised value.
- The schema names the function and `vocabulary.functions` keys through a new `functionName` definition, the same pattern as `identifier` and `hookName`, rather than through `identifier` directly, matching how `vocabulary.hooks` names its keys through `hookName`.
