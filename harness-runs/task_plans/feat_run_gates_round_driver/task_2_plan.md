### Task 2 — Ship the `task_run_gates` graph and its `OUTER_LOOP_SCRIPTS` row

**Goal:** Ship the format-6 flow graph the run driver walks for Phase G's gate round, `cli/templates/scripts/flows/task_run_gates.graph.json`, and add its row to the shipped table, so `init` copies it beside the other flow graphs.

**Where this layer stops.** This task fixes the graph's nodes, functions, outcomes and bindings, which are the contract the flow host binds. Task 10 writes the function table that answers these exact function and outcome names. Task 11 holds the graph to that table and to the core. Task 12 walks it. This task writes no Python. Use these names byte for byte; every later task restates them.

### Targets

- `cli/templates/scripts/flows/task_run_gates.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] **The graph's top level.** `formatVersion` 6, `flow` `"task_run_gates"`, `start` `"resolve"`, `entries` `["resolve"]`, no counters, empty `paths` and `reports`.
  - The `description` says it: derives the Run gates round as G.0 does; runs one gate round through the main checkout's launcher and waits for its verdict; on `pass` ticks `G` and pushes; hands the engine session off at `G` on `fail`, on a launcher answer of `in-session` and on a G.0 arm that points at G.2 or G.4; returns to `resolve` when the wait is interrupted by STOP, the kill switch or a PAUSE.
  - `vocabulary.outcomes`: `run`, `hand_off`, `passed`, `failed`, `in_session`, `interrupted`, `committed`, `landed_wrong`, `pushed`, `push_held`, `branch_gone`, and `error` with `"held": true`.
  - Declare no `verdict` on any outcome: these are function outcomes, not a review round's.
  - `vocabulary.bindings`: `<ask>` (`interrupt`, `resumeOutcome` `answered`), `<escalate>` (`stop`, reasons `["branch_gone"]`), `<gates_end>` (`end`).
  - `vocabulary.functions`: `resolve_gate_round`, `run_gate_round`, `flip_run_gates`, `push_branch`. `predicates`: `{}`.
- [ ] **The nodes**, all `"kind": "function"`.
  - **`resolve`** (`resolve_gate_round`): `run` → `gates`; `hand_off` → binding `<gates_end>`; `error` → `<ask>` resuming at `resolve`.
  - **`gates`** (`run_gate_round`): `passed` → `flip`; `failed` and `in_session` → binding `<gates_end>`; `interrupted` → `resolve`; `error` → `<ask>` resuming at `gates`.
  - **`flip`** (`flip_run_gates`): `committed` → `push`; `landed_wrong` and `error` → `<ask>` resuming at `flip`.
  - **`push`** (`push_branch`): `pushed` → binding `<gates_end>`; `push_held` and `error` → `<ask>` resuming at `push`; `branch_gone` → `<escalate>` with reason `branch_gone`.
  - Copy the edge shapes from `cli/templates/scripts/flows/task_skeptic_review.graph.json` → `pass_flip` and `review_push`.
  - The `interrupted` → `resolve` cycle carries no counter: GraphScene's STOP and PAUSE checks before the `resolve` set end it, and check 3 `fail-cycle-capped` covers only fail-verdict outcomes.
  - **Deviations from plan:** The plan routes `resolve` `hand_off`, `gates` `failed` / `in_session` and `push` `pushed` straight to binding `<gates_end>`. GraphScene rejects that: an edge whose binding is an `end` gets "binding '<gates_end>' is an end; only a terminal node takes one" (`graphscene/src/graphscene/engine/vocabulary.py` → `_binding_edge_violations`). Implemented as the skeptic graph's `loop_end` is: those four edges are `"to": "gates_end"`, and a fifth node, `gates_end` (`"kind": "terminal"`, `"binding": "<gates_end>"`), is the only node that is not `"kind": "function"`. Tasks 10–12 should take `gates_end` as the terminal node's id.
- [ ] **`outerLoopScripts.ts`.** Add `Object.freeze({ file: 'task_run_gates.graph.json', subdir: 'flows', mode: 0o644, agentInvocable: false })` beside the `task_skeptic_review.graph.json` row.
- [ ] **`outer-loop-scripts.test.mjs`.** Add `['flows/task_run_gates.graph.json', 0o644]` to the shipped-file table beside the skeptic graph's entry.

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes, the new graph copied verbatim with mode `0644`.
- `npm run validate:graphscene-schema` is Task 16's to extend. Here, check by reading that every node's outcomes are declared in `vocabulary.outcomes` and every function in `vocabulary.functions`. Every `error` and `landed_wrong` edge is an `<ask>` binding resuming at its own node: the rule `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* requires it, and `.claude/context/devscene-flow-host.md` → `## Errors` restates it.
