### Task 1 — Extend the `task_run_gates` graph with G.2's writer, its architecture gate, G.3's commit and the plan's route

**Goal:** Grow the shipped Phase G graph, `cli/templates/scripts/flows/task_run_gates.graph.json`, so the run driver writes, reviews and commits a failing round's test fix plan itself, takes the `fixable: 0` park and its answer mode, and hands the engine session off at `G` only when the committed plan has open entries.

**Where this layer stops.** This task fixes the graph's node ids, function names, outcomes, bindings and counter: the contract every flow-host task binds. It writes no Python. Task 6 renders the three dispatch nodes' prompts, Task 7 turns the writer's and the gate's returns into these outcomes, Task 8 answers the function nodes, Task 9 writes the parks the new `<escalate>` reasons raise, Task 10 holds the graph to the core and the function table, and Task 12 walks it. Use every name below byte for byte.

### Targets

- `cli/templates/scripts/flows/task_run_gates.graph.json`

**Work:**

- [ ] **Top level and vocabulary.** Keep `formatVersion` 6, `flow` `task_run_gates`, `start` `resolve`, `entries` `["resolve"]`, empty `paths` and `reports`. Set `counters` to `{"iteration": {"cap": 5}}`.
  - `vocabulary.outcomes`: keep `run`, `hand_off`, `passed`, `failed`, `in_session`, `interrupted`, `committed`, `landed_wrong`, `pushed`, `push_held`, `branch_gone`, and `error` with `"held": true`. Add `answer`, `capped`, `returned`, `unfixable`, `questions`, `fix`, `rerun`, `blocker` with `"held": true`, `PASS` with `"verdict": "pass"` and `FAIL` with `"verdict": "fail"`.
  - `vocabulary.bindings`: keep `<ask>` and `<gates_end>`. Widen `<escalate>`'s `reasons` to `["branch_gone", "questions", "blocker", "error", "cap", "unfixable"]`.
  - `vocabulary.functions`: `resolve_gate_round`, `run_gate_round`, `commit_fix_plan`, `route_fix_plan`, `flip_run_gates`, `push_branch`.
  - Rewrite `description` to say the driver now runs G.0, G.1, G.2, G.3 and the re-run after a no-code answer. It hands off at `G` when the committed plan has open entries, on G.0's `fix` arm, on `in-session`, and on a `fail` at the round cap.
- [ ] **Changed routes on the existing nodes.**
  - `resolve`: `run` → `gates`; `answer` → `answer`; `hand_off` → `gates_end`; `error` → `<ask>` resuming at `resolve`.
  - `gates`: `passed` → `flip`; `failed` → `write`; `capped` and `in_session` → `gates_end`; `interrupted` → `resolve`; `error` → `<ask>` at `gates`.
  - `flip`, `push` and `gates_end` are unchanged.
- [ ] **Three writer dispatch nodes and one gate node**, each `"kind": "dispatch"` with **no** `promptSource` (Task 6 takes the prompts from `host/gate_templates/`, and Task 10 exempts this flow from check 10).
  - `write`, `answer` and `revise`: `agent` `test-fix-plan-writer`, `heartbeat` `[G · test-fix-plan · iter {iteration}] → test-fix-plan-writer`. Their outcomes: `returned` → `gate`; `unfixable` → `commit_plan`; `questions`, `blocker` and `error` → `<escalate>` with the reason of the same name.
  - `gate`: `agent` `architecture-reviewer`, `heartbeat` `[G · test-fix-plan · arch · iter {iteration}] → architecture-reviewer`. `PASS` → `commit_plan` with `"reset": "iteration"`. `FAIL` → `revise` with `"increment": "iteration"` and `onCap` → `<escalate>`, reason `cap`, summary `the test fix plan did not pass its architecture gate in {cap} iterations`. `blocker` and `error` → `<escalate>` with their reasons.
- [ ] **Three function nodes after the plan.** Copy the edge shapes from `task_skeptic_review.graph.json` → `commit_questions` and `questions_push`.
  - `commit_plan` (`commit_fix_plan`): `committed` → `plan_push`; `landed_wrong` and `error` → `<ask>` at `commit_plan`.
  - `plan_push` (`push_branch`): `pushed` → `route`; `push_held` and `error` → `<ask>` at `plan_push`; `branch_gone` → `<escalate>`, reason `branch_gone`.
  - `route` (`route_fix_plan`): `fix` → `gates_end`; `rerun` → `resolve` with `"reset": "iteration"`; `unfixable` → `<escalate>`, reason `unfixable`; `error` → `<ask>` at `route`.
- [ ] **Self-check against GraphScene's static rules before saving.** Every outcome a node routes is declared in `vocabulary.outcomes`, and every function in `vocabulary.functions`. Every function node's `error` edge, and `commit_plan`'s `landed_wrong` edge, is an `<ask>` binding resuming at that node. An edge into `<gates_end>` goes through `"to": "gates_end"`, since only a terminal node takes an `end` binding. The `FAIL` → `revise` → `gate` cycle is capped by `iteration`, and `rerun` → `resolve` carries no verdict.

**Verification:**

- By reading: each node and edge above is present with exactly these names, and no dispatch node declares `promptSource` or `findingsFolder`. The graph is loaded and checked by `tests/test_core_agreement.py` (Task 10) and walked by `tests/test_run_gates_drive.py` (Task 14).
- `git diff` shows only `cli/templates/scripts/flows/task_run_gates.graph.json`. The self-adopted `scripts/flows/` copy is re-rendered after the merge, not by this task.

**Deviations from plan:**

- Evidence downgrade: the Work item's self-check against GraphScene's static rules was to be backed by `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_run_gates.graph.json`; that Bash call was refused (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`). The self-check rests on reading alone: every routed outcome is declared in `vocabulary.outcomes`, every `function` in `vocabulary.functions`, every `<escalate>` `reason` in its `reasons`, every function node's `error` (and `commit_plan`'s `landed_wrong`) is an `<ask>` resuming at that node, and `gates_end` is the only `end` binding. Task 10's `tests/test_core_agreement.py` and the Run gates phase load the graph.
