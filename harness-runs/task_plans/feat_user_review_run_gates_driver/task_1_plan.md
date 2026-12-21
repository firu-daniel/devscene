### Task 1 — Add the graph the run driver walks for a round's Run gates

**Goal:** Ship `user_review_run_gates.graph.json`, the graph of one user-review round's Run gates as far as its test fixes.

**Where this task stops.** It adds data only. The functions the graph names are the task run's `host/run_gates.py` → `RunGatesFunctions`, which Task 4 keys by gate key and ledger entry. The parks are Task 6's, the checks that hold the graph to the plugin documents Task 9's, and the engine row Task 10's. This repository's own copy under `scripts/flows/` is Task 17's. A task run's `task_run_gates.graph.json` is not changed.

**The graph's shape.** It is `cli/templates/scripts/flows/task_run_gates.graph.json` without the fix loop. Where the task graph's `resolve` sends the `fix` arm into `pick`, this graph ends the walk at its terminal, so the driver hands the fixes to the engine session. There are no `pick`, `implement`, `advance`, `commit` or `fix_push` nodes, no `layer` or `redo` counters, and no `pick_entry`, `advance_layer` or `commit_entry` functions.

### Targets

- `cli/templates/scripts/flows/user_review_run_gates.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] The graph: `formatVersion` 6, `flow` `user_review_run_gates`, `start` and only entry `resolve`, one counter `iteration` with `cap` 5, `paths` `{}`, no reports, no `ledger` edge. Its `description` says what each node does, as the task graph's does, that the walk ends at `gates_end` on the round's `fix` arm and on a launcher answer of `in-session`, so the engine session makes the fixes, and that its only reader is `devscene-run-driver`.
- [ ] `vocabulary`: the outcomes `run`, `answer`, `fix`, `passed`, `failed`, `in_session`, `interrupted`, `committed`, `landed_wrong`, `pushed`, `push_held`, `branch_gone`, `round_cap`, `returned`, `not_fixable`, `questions`, `unfixable`, `error` and `blocker` (both `held`), `PASS` (verdict `pass`) and `FAIL` (verdict `fail`). Bindings: `<ask>` is `interrupt` with `resumeOutcome` `answered`; `<escalate>` is `stop` with the reasons `branch_gone`, `not_fixable`, `questions`, `blocker`, `error`, `cap` and `round_cap`; `<gates_end>` is `end`. Functions: `resolve_gate_round`, `run_gate_round`, `flip_run_gates`, `push_branch`, `commit_test_fix_plan`.
- [ ] The nodes of the table below. `write`, `revise` and `arch` copy the task graph's nodes byte for byte — agent, `heartbeat`, `promptSource` and outcomes — and so do `commit_plan`, `plan_push`, `unfixable_push`, `flip` and `push`.
- [ ] `outerLoopScripts.ts`: a row for the file after `user_review_ui_test_plan.graph.json`, same `subdir`, `mode` `0o644` and `agentInvocable: false`, with the comment its neighbours carry. `outer-loop-scripts.test.mjs`: the file in `WALKER_FILES`, mode `0o644`.

| Node | Kind | Outcomes |
|---|---|---|
| `resolve` | function `resolve_gate_round` | `run` → `gates`; `answer` → `write`; `fix` → `gates_end`; `error` → `<ask>`, resume `resolve` |
| `gates` | function `run_gate_round` | `passed` → `flip`; `failed` → `write`; `round_cap` → `<escalate>` reason `round_cap`; `in_session` → `gates_end`; `interrupted` → `resolve`; `error` → `<ask>`, resume `gates` |
| `write`, `revise` | dispatch `test-fix-plan-writer` | as the task graph's |
| `arch` | dispatch `architecture-reviewer` | as the task graph's: `FAIL` → `revise` with `increment` `iteration` and its `onCap` |
| `commit_plan` | function `commit_test_fix_plan` | `committed` → `plan_push`, `unfixable` → `unfixable_push`, each with `reset` `iteration`; `landed_wrong` and `error` → `<ask>`, resume `commit_plan` |
| `plan_push` | function `push_branch` | `pushed` → `resolve`; `push_held` and `error` → `<ask>`, resume `plan_push`; `branch_gone` → `<escalate>` |
| `unfixable_push` | function `push_branch` | `pushed` → `<escalate>` reason `not_fixable`; the rest as `plan_push` |
| `flip` | function `flip_run_gates` | `committed` → `push`; `landed_wrong` and `error` → `<ask>`, resume `flip` |
| `push` | function `push_branch` | `pushed` → `gates_end`; the rest as `plan_push` |
| `gates_end` | terminal `<gates_end>` | — |

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- The file parses as JSON, and every outcome, binding, stop reason and function a node names is declared in its `vocabulary`.
- Every outcome of `plugin/schemas/test-fix-plan-writer.return.json` and `plugin/schemas/architecture-reviewer.return.json` that the task graph routes at `write`, `revise` and `arch` has the same edge here.
