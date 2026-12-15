### Task 1 — Route `park_point_landed` to `advance` in every shipped unit-loop graph

**Goal:** Every shipped graph that dispatches `layer-implementer` from its `implement` node accepts the new implementer outcome `park_point_landed` and routes it the way it routes `prohibited`: to `advance`, resetting `iteration`. A landed park point then skips per-unit review and reaches the unit's commit.

**Background this task acts on.** `park_point_landed` is the outcome a park-point unit returns once the person's change is on `HEAD`. A park point is a unit that waits on a change only a person can make. The token is a wire literal. Spell it byte-for-byte as `park_point_landed`, with no other spelling and no space. This task adds no `<escalate>` reason: the outcome never escalates.

**Where this layer stops.** This task edits graph JSON only. The outcome's definition is Task 2's (`plugin/schemas/layer-implementer.return.json`, `plugin/agents/layer-implementer.md`). Keeping the commit off `--require-work` is Task 4's (`devscene-flow-host`). Task 4 also extends the canonical generator `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document`, which the flow-host suite holds these files equal to. Until Task 4 lands, that suite's graph-equality cases disagree with these files. This task does not run them. Task 5 makes this repository's self-adopted copies under `scripts/flows/` byte-identical to these files. Do not touch `scripts/flows/` here.

### Targets

- `cli/templates/scripts/flows/task_implementation.graph.json`
- `cli/templates/scripts/flows/task_parity_review.graph.json`
- `cli/templates/scripts/flows/task_architecture_review.graph.json`
- `cli/templates/scripts/flows/task_branch_review.graph.json`
- `cli/templates/scripts/flows/task_skeptic_review.graph.json`
- `cli/templates/scripts/flows/task_run_gates.graph.json`

**Work:**

- [ ] In each of the five unit-loop graphs (`task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review`, `task_skeptic_review`), make two insertions:
  - `vocabulary.outcomes`: insert `"park_point_landed": {}` immediately after `"already_passing": {}`.
  - `nodes.implement.outcomes`: insert `"park_point_landed": { "to": "advance", "reset": "iteration" }` immediately after the `already_passing` edge. This is the same edge `prohibited` carries in that node.

  Use the file's existing two-space, one-key-per-line layout.
- [ ] In `task_run_gates.graph.json`, make the same two insertions: in its `vocabulary.outcomes`, and in its `implement` node (the Run gates fix loop's implementer). There too, `park_point_landed` goes `{ "to": "advance", "reset": "iteration" }`, beside `prohibited` and `already_passing`. Change no other node, edge, counter or binding in any of the six files.

**Verification:**

- `git diff --stat` lists exactly the six files above, each with a small number of added lines and no deleted line.
- In each file, `git diff -U0 -- <file>` shows only the `park_point_landed` vocabulary key and the `park_point_landed` edge, the edge reading `"to": "advance"` and `"reset": "iteration"`.
- `grep -c park_point_landed <file>` is non-zero for each file. The edge sits inside `nodes.implement.outcomes`, never under `<escalate>`'s `reasons`.
