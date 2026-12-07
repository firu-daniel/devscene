### Task 8 — The canonical block gains `closes_row`, and the shipped graph is held to it

**Goal:** The loop's one generator, `tests/entry_loop_graph.py` → `entry_loop_document`, builds the row-closing variant too, and a test holds the shipped `cli/templates/scripts/flows/task_implementation.graph.json` to it, so the copy the graph file must be (GraphScene has no include) can never drift. The same suite closes one gap `feat_entry_loops_budget_stop`'s fix round left open: a unit redone after a `no_work` refusal keeps its `dispositioned:` note.

**Depends on:**
- Task 1, which wrote `cli/templates/scripts/flows/task_implementation.graph.json`: the block for `review=False, already_passing_closes=False`, with `flow` `task_implementation`, its own `description`, `pick`'s `done` routed to `close`, function `flip_row_entry` declared after `push_branch`, and two nodes after `push` — `close` (function `flip_row_entry`: `committed` → `close_push`; `landed_wrong` and `error` → `<ask>` resuming at `close`) and `close_push` (function `push_branch`: `pushed` → `loop_end`; `push_held` and `error` → `<ask>` resuming at `close_push`; `branch_gone` → `<escalate>` reason `branch_gone`).
- Task 7, which added `host/entry_loop.py` → `FLIP_ROW_ENTRY` (`"flip_row_entry"`) to `FUNCTIONS` and `LoopRow.ledger_entry`, and made `decide_loop_entry` start at `pick` while the row's ledger entry is open.

**Where this task stops.** The shipped file is Task 1's and this task never edits it. Build the generator to the contract above; if the equality test then fails because the file departs from that contract, return an `outcome` of `blocker` naming the differing key path — a defect in Task 1's landed work, not a scope to grow. Core agreement over the graph is Task 11's.

### Targets

- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`

**Work:**

- [ ] `entry_loop_document(*, review, already_passing_closes, closes_row=False)`: with `closes_row`, route `pick`'s `done` to `close` and add the `close` and `close_push` nodes and the `flip_row_entry` function declaration exactly as stated above, importing `FLIP_ROW_ENTRY` and the outcome constants from their owners (never retyped literals); add `CLOSE_NODE` / `CLOSE_PUSH_NODE` constants beside `PUSH_NODE`. `entry_loop_graph` passes the keyword through. Update the module docstring's rule.
- [ ] `test_entry_loop_graph.py`: extend the variant parametrisation of `test_every_variant_loads` and `test_every_function_node_parks_its_error_at_itself` to `closes_row` both ways; add a test that `json.loads` of the shipped file, read-only from `cli/templates/scripts/flows/task_implementation.graph.json` relative to the repository root, equals `entry_loop_document(review=False, already_passing_closes=False, closes_row=True)` with its `flow` and `description` replaced by the file's own, and that the file's `flow` is `task_implementation`.
- [ ] A walk test on the `closes_row` variant, in the suite's existing style (planted index, ledger and wrapper, fake executor): an index whose entries are all `[x]` with ledger entry `A` `[ ]` walks `pick` → `close` → `close_push` → `End`, the wrapper called once with `--artifact ledger-flip --entry A`; and two single-layer tasks walk both units, then the flip, then end.
- [ ] The left-open case: a unit whose first attempt returns `implemented` and whose commit refuses with exit 5 (`no_work`) is redone from `pick`; the redo's implementer returns `prohibited` with a `cause`; the redo's commit lands and its progress line carries `dispositioned: <cause>` — the expected line written as a literal from `host/entry_loop.py`'s rule, never taken from the output.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_entry_loop_graph.py` passes, the shipped-file equality and the `no_work` redo case included.
