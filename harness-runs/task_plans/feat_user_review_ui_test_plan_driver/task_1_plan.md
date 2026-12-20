### Task 1 — Add the graph the run driver walks to update the UI-test plan

**Goal:** Ship `user_review_ui_test_plan.graph.json`, the graph of one UI-test plan update in a user-review round.

**Where this task stops.** It adds data only. The functions the graph names are Task 5's, the parks Task 6's, the checks that hold the graph to the plugin documents Task 8's, and the engine row Task 9's. This repository's own copy under `scripts/flows/` is Task 16's.

### Targets

- `cli/templates/scripts/flows/user_review_ui_test_plan.graph.json` (new)
- `cli/src/generators/outerLoopScripts.ts`
- `cli/test/outer-loop-scripts.test.mjs`

**Work:**

- [ ] The graph: `formatVersion` 6, `flow` `user_review_ui_test_plan`, `start` and only entry `ui_tests_writer`, one counter `redo` with `cap` 2, no reports, no `ledger` edge. The counter bounds how often a walk starts the writer again because the plan files were not what it left: the second `redo` stops the walk. Its `description` says what each node does, as `task_branch_statistics.graph.json`'s does, and that its only reader is `devscene-run-driver`.
- [ ] `paths`: `fix_plan_index` `{state_dir}/user_reviews/{branch}_fix_plan{round_suffix}.md`, `fix_plan_files` `{state_dir}/user_reviews/{branch}_fix_plan{round_suffix}/`, `ui_test_index` `{state_dir}/ui_test_plans/{branch}_ui_test_plan.md`, `ui_test_files` `{state_dir}/ui_test_plans/{branch}/`.
- [ ] The nodes and edges of the table below. Bindings: `<ask>` and `<writer_ask>` are `interrupt` with `resumeOutcome` `answered`; `<escalate>` is `stop` with the one reason `plan_changed`; `<update_end>` is `end`. `error` is `held`; no outcome carries a verdict. `ui_tests_writer` dispatches `ui-tests-plan-writer`, with heartbeat `[QA · ui-test-augment · iter {iteration}] → ui-tests-plan-writer` and `promptSource` `instructions/user_review_fixes_instructions_core.md → ## Phase QA — UI-test augment + QA loop → ### QA.0 Update the UI-test plan`.
- [ ] `outerLoopScripts.ts`: a row for the file after `user_review_fixes.graph.json`, same `subdir`, `mode` and `agentInvocable: false`, with the comment its neighbours carry. `outer-loop-scripts.test.mjs`: the file in `WALKER_FILES`, mode `0o644`.

| Node | Kind, function | Outcomes |
|---|---|---|
| `ui_tests_writer` | dispatch | `returned` → `commit_update`; `no_ui` → `tick`; `questions` → `commit_questions`; `blocker` and `error` → `<writer_ask>`, resume `ui_tests_writer` |
| `commit_update` | function `commit_ui_test_update` | `committed` → `update_end`; `nothing` → `tick`; `redo` → `ui_tests_writer`, `increment` `redo`, `onCap` `<escalate>` with reason `plan_changed` and summary `the plan files were not what the writer left {cap} times`; `landed_wrong` and `error` → `<ask>`, resume `commit_update` |
| `commit_questions` | function `commit_ui_test_questions` | `committed` → `<writer_ask>`, resume `ui_tests_writer`; `landed_wrong` and `error` → `<ask>`, resume `commit_questions` |
| `tick` | function `tick_ui_test_update` | `committed` → `update_end`; `landed_wrong` and `error` → `<ask>`, resume `tick` |
| `update_end` | terminal `<update_end>` | — |

**Verification:**

- `npm test --workspace cli -- test/outer-loop-scripts.test.mjs` passes.
- The file parses as JSON, and every outcome, binding, stop reason and function a node names is declared in its `vocabulary`.
- Every outcome of `plugin/schemas/ui-tests-plan-writer.return.json` has an edge at `ui_tests_writer`.
