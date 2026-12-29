### Task 2 — Ship the graph of the interactive tests

**Goal:** `cli/templates/scripts/flows/task_interactive_tests.graph.json` declares the loop over a branch's interactive tests, and `init` ships it beside the other graphs.

**Depends on:** Task 1, which leaves one fenced block under the heading the `test` node names.

**Where this task stops.** The functions named here are Task 11's, the row that walks the graph is Task 13's, and the checks that hold the graph to the plugin are Task 14's. This repository's own copy under `scripts/flows/` and the schema check in `package.json` are Task 30's.

### Targets

- `cli/templates/scripts/flows/task_interactive_tests.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`
- `cli/templates/scripts/README.md`

**Work:**

- [ ] The graph: flow `task_interactive_tests`, start and only entry `resolve`, in the format of `task_run_gates.graph.json`. Its `paths` are `ui_test_index` and `ui_test_files`, as in `user_review_ui_test_plan.graph.json`. Every function node routes `error` to `<ask>` resuming at itself, every commit node routes `landed_wrong` the same way, and every push node has the four edges `task_run_gates` gives its `push` node.

  | Node | Kind and name | Other outcomes |
  |---|---|---|
  | `resolve` | function `resolve_test_round` | `run` → `pick`; `passed` → `tick`; `fix` → `<fixes>`; `round_cap` → `<escalate>` with that reason |
  | `pick` | function `pick_test` | `next` → `server`; `uncommitted_pass` → `commit_open_pass`; `done` → `conclude` |
  | `server` | function `start_dev_server` | `ready` → `test`; `not_started` → `<ask>` resuming at `server`; `interrupted` → `resolve` |
  | `test` | dispatch `qa-tester` | `PASS` → `commit_pass`; `FAIL` → `pick`; `blocked` → `pick`; `blocker` and `error` → `<escalate>` with that reason |
  | `commit_pass` | function `commit_test_pass`, `atomicWithPredecessor` | `committed` → `pass_push` |
  | `commit_open_pass` | function `commit_test_pass`, not flagged | `committed` → `pass_push` |
  | `pass_push` | function `push_branch` | `pushed` → `pick` |
  | `conclude` | function `conclude_test_round` | `passed` → `tick`; `failed` → `commit_findings` |
  | `commit_findings` | function `commit_test_findings` | `committed` → `findings_push` |
  | `findings_push` | function `push_branch` | `pushed` → `resolve` |
  | `tick` | function `tick_interactive_tests` | `committed` → `tick_push` |
  | `tick_push` | function `push_branch` | `pushed` → `tests_end` |
  | `tests_end` | terminal `<tests_end>` | |

  Two nodes commit a pass because GraphScene's check `atomic-one-predecessor` allows a flagged node one predecessor. `commit_pass` has only `test`, so a PAUSE waits for the commit of a test that just passed. `commit_open_pass` commits a pass that an earlier, interrupted call left uncommitted.

  `<fixes>` and `<tests_end>` are both `end` bindings. If the schema allows no binding edge to an `end` binding, route `fix` to a terminal node `fixes` bound to it.
- [ ] The `test` node: `heartbeat` `[E · qa · test · iter 0] → qa-tester`, and `promptSource` `instructions/plan_orchestration_instructions_core.md → ## Phase E — QA testing → ### E.1 Run QA (one qa-tester dispatch per test case)`. The vocabulary declares `PASS`, `blocker` and `error` as `task_run_gates` does, the last two `held`. It declares `FAIL` as `{}`, with no `verdict`: one failed test does not decide the round, `conclude` does. With the verdict `fail`, GraphScene's check `fail-cycle-capped` would refuse the way from `test` through `pick` back to `test`. Put no counter on that edge, since its cap would limit how many tests of a round may fail.
- [ ] The `description`: what each node does, that a round collects every result before `conclude` decides it, that `fix` ends the walk so that the session makes the fixes, and that only a run typed in a terminal walks the graph, since a headless run skips `E`.
- [ ] `outerLoopScripts.ts` and its suite: one row for the file, beside the other graphs and with their settings. Add the file to the graph list of `cli/templates/scripts/README.md`.

**Verification:**

- The graph is valid against the flow-graph schema the other graphs are validated with, and has no node that cannot be reached.
- The graph has no `graphscene.static_violations`, which the schema check does not show. `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_interactive_tests.graph.json` reports none.
- A second `init` changes nothing the first one wrote, by the suite's existing assertion over every row.

**Deviations from plan:**

- The plan spells the `test` node's heartbeat `[E · qa · test · iter 0] → qa-tester`. The schema requires `{iteration}` in every dispatch node's heartbeat (`flow-graph.schema.json` → `dispatchNode` → `heartbeat`). Implemented as `[E · qa · test · iter {iteration}] → qa-tester`, with no `iteration` counter declared, as `user_review_ui_test_plan.graph.json` does.
- Evidence downgrade: "The graph has no `graphscene.static_violations`" was not executed. `uv run --frozen --no-sync --project graphscene graphscene check cli/templates/scripts/flows/task_interactive_tests.graph.json` was refused by the permission mode (*"Permission to use Bash has been denied because Claude Code is running in don't ask mode"*). The claim, reachability included, rests on reading the graph against `graphscene/src/graphscene/engine/static_check.py`: every node is reached from `resolve` and reaches a terminal or a stop, no outcome declares the verdict `fail`, the graph has no round, and `commit_pass`, the one flagged node, has `test` as its only predecessor. The flow-graph schema check was executed and passes.
