### Task 6 — Read a park's origin against its own graph: `origin_node`

**Goal:** Give the host one reader of a park's origin that tells which graph raised it. Once this branch ships, three loop graphs — `task_implementation`, `task_parity_review`, `task_architecture_review` — share the node ids `pick`, `implement`, `advance`, `commit`, `push`, `close` and `close_push`, so a park written as the bare node id would read as standing in every one of them. A loop row's park will be raised by `<flow> <node>` (Task 10 writes that form), as the setup row's parks already are (`task_setup <node>`).

**Story-wide constraint this task acts on.** Planning parks keep their bare-node origin and the setup row keeps `setup_origin`; this task changes neither reading.

**Where this task stops.** It adds the reader and moves `function_origin` onto it. Its other consumers are each updated by the task that owns their file: `host/loop_entry.py` by Task 9, `host/loop_answers.py` by Task 8; the writer of the qualified form, `host/loop_exits.py`, by Task 10.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`
- `devscene-flow-host/tests/test_call_failures.py`

**Work:**

- [ ] Add `def origin_node(graph: FlowGraph, raised_by: str | None) -> str`: split `raised_by` (or `""`) on single spaces; when it has at least two words, the first equals `graph.flow` and the second is a key of `graph.nodes`, return the second; otherwise return `raised_by_node(raised_by)`, today's first word. A trailing ` (script-driven planning)` suffix is just later words and never changes the answer.
- [ ] `function_origin(graph, pair)` reads its origin through `origin_node(graph, pair.raised_by)`; the rest of its rule is unchanged, so `answered_function_interrupt` follows.
- [ ] Docstring: `origin_node`'s rule; `raised_by_node` stays as the bare-node reading; `function_origin`'s bullet names `origin_node`.
- [ ] `tests/test_call_failures.py`, with the shipped `cli/templates/scripts/flows/task_implementation.graph.json` loaded read-only: `origin_node(graph, "task_implementation commit (script-driven planning)") == "commit"`; `origin_node(graph, "task_parity_review commit (script-driven planning)") == "task_parity_review"`, which is no node of that graph; `origin_node(graph, "commit (script-driven planning)") == "commit"`; and `function_origin` over a pair raised by `task_implementation close` answers `close`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_call_failures.py` passes, its existing cases unchanged.
- `grep -rn 'raised_by_node' devscene-flow-host/src` shows `call_failures.py`, and `loop_entry.py` / `loop_answers.py` until Tasks 9 and 8 move them.

**Deviations from plan:** Evidence downgrade — the first `**Verification:**` bullet was not executed: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_call_failures.py` was refused by the tool layer ("Permission to use Bash has been denied because Claude Code is running in don't ask mode"), and so were the tree guards `tests/test_boundary.py` and `tests/test_layers.py` run the same way. The new cases' expected values rest on reading `cli/templates/scripts/flows/task_implementation.graph.json` (`"flow": "task_implementation"`; `commit` and `close` are `function` nodes; no node `task_parity_review`) and `graphscene` `FlowGraph.flow`; the change's type and lint correctness rests on `bash scripts/typecheck.sh`, run whole-tree and reporting `devscene-flow-host lint PASS`, `devscene-flow-host typecheck PASS` and `PASS: typecheck`. The test file runs in the Run gates phase's `<test_cmd>`. The second bullet was run: `grep -rn 'raised_by_node' devscene-flow-host/src` lists `call_failures.py`, `loop_answers.py` and `loop_entry.py`.
