### Task 1 — Rename the route key to `milestone` in graph format 7

**Goal:** In GraphScene's graph format, a route's label is the key `milestone`, the format is 7, and a graph that uses the old key or the old format is refused when it is loaded.

**Where this task stops.** The label's rules do not change: it is an optional string on an ordinary edge, matched by the same `pattern`. The passage type `LedgerPassage`, the saved-walk document, the public surface and `graphscene/README.md` are Task 2's. The shipped graphs under `cli/templates/scripts/flows/` are Task 3's, and do not load until then. No file under `graphscene/` may name DevScene's ledger once Task 6 has landed, so write no new sentence that does.

### Targets

- `graphscene/src/graphscene/schemas/flow-graph.schema.json`
- `graphscene/src/graphscene/model/flow_graph.py`
- `graphscene/src/graphscene/adapters/builder.py`, `graphscene/src/graphscene/adapters/schema.py`
- `graphscene/src/graphscene/engine/transitions.py`, and the docstrings of `engine/references.py`, `engine/static_check.py`, `engine/vocabulary.py` and `facade/loading.py` under `graphscene/src/graphscene/`
- `graphscene/tests/fixtures/flow_graph/*.json`, except `schema_negative_format_version_3.json`
- `graphscene/tests/test_flow_graph_schema.py`, `graphscene/tests/adapters/test_builder.py`, `graphscene/tests/adapters/test_schema.py`, `graphscene/tests/engine/test_references.py`, `graphscene/tests/engine/test_static_check.py`, `graphscene/tests/engine/test_vocabulary.py`, `graphscene/tests/facade/test_run_mode.py`

**Work:**

- [ ] `flow-graph.schema.json`: in `definitions.ordinaryEdge.properties`, replace the key `ledger` with `milestone`, keeping `type` and `pattern`, with the description *"A label for a point the walk reaches on this route. The next step the walk returns lists it among the passages it carries."* Set `properties.formatVersion.const` to 7 and the top-level description's "format 6" to "format 7". The raise follows that property's own description: *"A change to the key set raises it"*.
- [ ] `flow_graph.py`: rename the field `RouteEdge.ledger` to `milestone`, in the same position (`graphscene/tests/model/test_flow_graph.py` builds the class by position). Add a read-only property `ledger` that returns `self.milestone`, typed `str | None`. It is temporary: `devscene-flow-host` still reads `edge.ledger`, and the whole-tree type check has to pass at this commit. Task 6 removes it, so give it a one-line comment saying only that it is temporary. Change `FlowGraph.format_version` from `Literal[6]` to `Literal[7]`.
- [ ] `builder.py`: read `milestone=_opt_str(fields, "milestone", path)`, and refuse a `formatVersion` other than 7 with `formatVersion: expected 7`. `build_flow_graph` passes `format_version=7` to the `FlowGraph` it returns. `transitions.py` → `follow_edge`: read `edge.milestone`, still appending `LedgerPassage(edge.milestone)`, and change the module docstring's "records the edge's report and ledger entry" to "records the edge's report and milestone". Change "format-6" to "format-7" in every module docstring under `graphscene/src/graphscene/` that states it.
- [ ] Fixtures and planted graphs: set `formatVersion` to 7 in every listed fixture and in each planted graph of the listed test files, and "format-6" to "format-7" in those files' docstrings. `schema_negative_format_version_3.json` keeps 3, its one intended violation. No fixture's other content changes.
- [ ] Tests: `test_flow_graph_schema.py` asserts `const` 7 and its test is renamed to match. `test_builder.py` uses `milestone` in the planted edge, the attribute assertion and both `RouteEdge(...)` values, with the neutral label `draft.done` in place of `P1.2`, and asserts `graph.format_version == 7`. In `test_schema.py`, the refused older format becomes 6 (`Violation("formatVersion", "7 was expected")`), and a new case adds a key an ordinary edge does not declare to `valid_generic.json`'s `draft` → `done` edge and asserts the one exact violation, at that edge's path. Use a made-up key such as `label`; Task 5 covers the retired key itself against DevScene's own graph.

**Verification:**

- The seven edited test files pass.
- `git grep -n '"formatVersion": 6' -- graphscene` prints nothing.
- `git grep -nE 'format_version.*6|Literal\[6\]' -- graphscene` prints nothing: the model's type, the builder and their tests all state 7.
- `git grep -nE 'format[- ]6' -- graphscene/src graphscene/tests` prints nothing except, at most, the refused-format case in `test_schema.py`.
- `git grep -n '"ledger"' -- graphscene/src/graphscene/schemas graphscene/src/graphscene/adapters/builder.py` prints nothing.
- The type check reports no failure in `devscene-flow-host` caused by `RouteEdge`.
