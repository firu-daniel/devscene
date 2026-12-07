### Task 1 — Ship the `task_implementation` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Add the graph the run driver will walk for Phase A — `cli/templates/scripts/flows/task_implementation.graph.json`, flow `task_implementation` — and ship it into an adopter's `<scriptsDir>/flows/` beside the planning and setup graphs.

**Where this task stops.** It writes data and one shipped-table row. Nothing loads the graph until Task 12 adds the row to `host/phases.py` → `PHASE_TABLES`. The function `flip_row_entry` it names is Task 7's (`host/entry_loop.py`); the test that holds this file byte-for-byte to the canonical generator is Task 8's; core agreement over it is Task 11's; adding it to `package.json` → `validate:graphscene-schema` is Task 14's. Do not edit any of those files.

### Targets

- `cli/templates/scripts/flows/task_implementation.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`
- `cli/test/outer-loop-scripts.test.mjs` — the shipped-file list that names `flows/task_plan_writing.graph.json` and `flows/task_setup.graph.json` with mode `0o644`

**Work:**

- [ ] Write the graph as the canonical block `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document(review=False, already_passing_closes=False)` produces — read that function; it is the shape of record — with exactly these differences: `"flow": "task_implementation"`; `"description": "Phase A: the per-entry loop over the story index's first [ ] entry with no per-unit review — one implementer dispatch per unit, then one unit commit and a push — then, once no entry is open, the A ledger flip and its push."`; `pick`'s `done` routes `{"to": "close"}` instead of to `loop_end`; `vocabulary.functions` gains `"flip_row_entry": {}` after `push_branch`; and two nodes are added after `push` and before `loop_end`, in this order:
  - `close`: `{"kind": "function", "function": "flip_row_entry", "outcomes": {"committed": {"to": "close_push"}, "landed_wrong": {"binding": "<ask>", "resume": "close"}, "error": {"binding": "<ask>", "resume": "close"}}}`
  - `close_push`: `{"kind": "function", "function": "push_branch", "outcomes": {"pushed": {"to": "loop_end"}, "push_held": {"binding": "<ask>", "resume": "close_push"}, "branch_gone": {"binding": "<escalate>", "reason": "branch_gone"}, "error": {"binding": "<ask>", "resume": "close_push"}}}`
- [ ] Keep every other key, node, outcome, counter (`layer` cap 20, `iteration` cap 5, `redo` cap 2), binding and key order exactly as the generator emits them with `review=False` — no `review` node, no `PASS`/`FAIL` outcomes, `implement`'s `already_passing` to `<escalate>` reason `already_passing`. Serialise with two-space indentation and a trailing newline, as `cli/templates/scripts/flows/task_setup.graph.json` is.
- [ ] `outerLoopScripts.ts`: add `Object.freeze({ file: 'task_implementation.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` after the `task_setup.graph.json` row, with a one-line comment in the shape of that row's: the implementation graph the watcher's `--flows` directory carries for the run driver `devscene-run-driver`; no session walks it. Read `cli/src/core/writer.ts`'s re-run-contract table and the module header of `outerLoopScripts.ts`: if the existing graph rows reach the write policy through this table alone, add nothing else; if they carry a second entry anywhere, add the same for this file.
- [ ] `cli/test/outer-loop-scripts.test.mjs`: add `['flows/task_implementation.graph.json', 0o644]` beside the two existing `flows/` rows, so the suite asserts the file ships with its mode and verbatim.

**Verification:**

- `node schemas/validate.mjs validate -s graphscene/src/graphscene/schemas/flow-graph.schema.json -d cli/templates/scripts/flows/task_implementation.graph.json` exits 0.
- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, the new row included.
- The `close` and `close_push` nodes each route `error` to `<ask>` resuming at themselves, and `landed_wrong` / `push_held` likewise — the parks `harness-runs/lessons.md` → *"A failed deterministic step … parks so that answering it re-runs that step alone"* requires.
