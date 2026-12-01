### Task 7 — Move the shipped planning graph's hooks onto function nodes

**Goal:** Rewrite the planning graph `init` ships, `cli/templates/scripts/flows/task_plan_writing.graph.json`, at format 6. Its three hooks become function nodes that make the same wrapper calls in the same order, each flagged `atomicWithPredecessor`. Update the shipped `flow-walker.sh` header that names the format.

**Depends on:** Task 6. GraphScene now loads format 6 with these:

- `"kind": "function"` nodes carrying `function`, optional `args` (string values), optional `heartbeat`, `outcomes`, optional `skip`, `before`, `after` and `atomicWithPredecessor: true`;
- names declared under `vocabulary.functions`;
- a call that passes on the closed round it arrived with.

**Where this layer stops.** The function names below are a contract with the flow host. Task 8 implements each one in `devscene_flow_host.host.planning_functions` → `FUNCTIONS`. Task 9 drives this graph in run mode, and Task 11 walks it in step mode. Task 13 copies this file byte-for-byte to the self-adopted `scripts/flows/task_plan_writing.graph.json`.

### Targets

- `cli/templates/scripts/flows/task_plan_writing.graph.json`
- `cli/templates/scripts/flow-walker.sh` — the header line `formatVersion` / `5;` only.

**Work:**

- [ ] Top level:
  - `"formatVersion": 6`.
  - The `description` says format 6. It replaces "the graph's hooks are the host's commit and ledger points" with "the graph's function nodes are the host's commit and ledger points".
  - `vocabulary.hooks` is removed. `vocabulary.functions` declares `commit_plan_round`, `flip_ledger`, `commit_ui_test_plan` and `commit_task_plan`.
  - `vocabulary.outcomes` gains `"done": {}`.
  - `entries` gains `commit_ui_test_plan`, after `convergence`.
- [ ] `plan_round`:
  - Drop its `after`.
  - `PASS` becomes `{"to": "commit_round_pass", "reset": "iteration", "ledger": "P1"}`.
  - `FAIL` becomes `{"to": "commit_round_fail", "increment": "iteration", "onCap": {…unchanged…}}`, with its `prompt` removed from this edge.
- [ ] Add the function nodes. Each carries `"atomicWithPredecessor": true`, no `heartbeat`, and `"error": {"binding": "<escalate>", "reason": "error"}`. Their `done` edges:

  | Node | Function | `args` | `done` → |
  |---|---|---|---|
  | `commit_round_pass` | `commit_plan_round` | — | `{"to": "flip_p1"}` |
  | `flip_p1` | `flip_ledger` | `{"entry": "P1"}` | `{"to": "ui_writer"}` |
  | `commit_round_fail` | `commit_plan_round` | — | `{"to": "plan_writer", "prompt": "revision"}` |
  | `flip_p2` | `flip_ledger` | `{"entry": "P2"}` | `{"to": "commit_ui_test_plan"}` |
  | `flip_p2_no_ui` | `flip_ledger` | `{"entry": "P2"}` | `{"to": "commit_task_plan"}` |
  | `commit_ui_test_plan` | `commit_ui_test_plan` | — | `{"to": "commit_task_plan"}` |
  | `commit_task_plan` | `commit_task_plan` | — | `{"to": "flip_p3"}` |
  | `flip_p3` | `flip_ledger` | `{"entry": "P3"}` | `{"to": "convergence"}` |
- [ ] Re-route into the new nodes:
  - `ui_review` `PASS` → `flip_p2`, keeping its `ledger` and `report`.
  - `ui_writer` `no_ui` → `flip_p2_no_ui`, keeping its `ledger` and `report`.
  - Both `ui_writer` skips' `to` → `commit_task_plan`, keeping their `report`.
  - `convergence` drops its `before`, and is otherwise unchanged.

  Every other node, counter, path, report and predicate is unchanged.
- [ ] `flow-walker.sh`: in the header block under the `--skipped` lines, `formatVersion` / `5;` becomes `formatVersion` / `6;`. No other line changes.

**Verification:**

- `uv run --frozen --no-sync --project graphscene graphscene check` on `cli/templates/scripts/flows/task_plan_writing.graph.json` exits `0` and prints `{"stage": null, "violations": []}`. The flag form is as `graphscene/README.md` → `## The command line` gives it.
- Walk the file by hand, `PASS` and `FAIL` from `plan_round`, `PASS` and `no_ui` into convergence, and both `ui_writer` skips. The commits come in today's `PlanningHooks` order:
  - `PASS`: `plan-round`, then `ledger-flip P1`;
  - `FAIL`: `plan-round`;
  - `ui_review` `PASS`: `ledger-flip P2`, then `ui-test-plan`, then `task-plan`, then `ledger-flip P3`;
  - `no_ui`: `ledger-flip P2`, then `task-plan`, then `ledger-flip P3`;
  - a skip: `task-plan`, then `ledger-flip P3`.
- Every `"kind": "function"` node carries `"atomicWithPredecessor": true`, and no node carries `before` or `after`.
