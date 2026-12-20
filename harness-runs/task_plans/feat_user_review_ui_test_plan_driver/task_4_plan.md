### Task 4 — Prompt the writer and check what it left

**Goal:** Start every `ui-tests-plan-writer` run from the committed plan, with the round's fix plan and answers in its prompt, and leave on disk only what a finished run wrote.

**Depends on:**

- Task 1: the graph `user_review_ui_test_plan`, its dispatch node `ui_tests_writer` and its paths `fix_plan_index`, `fix_plan_files`, `ui_test_index` and `ui_test_files`. The first two carry `{round_suffix}`, which `host/fix_plan_graph.py` → `bind_review_round(graph, number)` fills.
- Task 3: `host/open_ui_test_update.py` → `UiTestUpdateStore` (`write(number, written)`, `read()`, `clear()`, each write and clear under `RefusalStore`'s lock), `plan_paths(state_dir, branch)` and `plan_changes(repo_root, state_dir, branch)`.

**Where this task stops.** It commits nothing. Task 5 commits what a finished run left, and Task 7 chooses the answered pairs handed in here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_dispatch.py` (new)
- `devscene-flow-host/tests/test_ui_test_plan_dispatch.py` (new)

**Work:**

- [ ] Own the graph's names as `Final`s here: `UI_TEST_PLAN_FLOW`, `UI_TESTS_WRITER_NODE`, the four path keys, `WRITER_ASK_BINDING` (`<writer_ask>`) and the outcomes `no_ui`, `questions` and `blocker`. Later tasks import them.
- [ ] `UiTestPlanPromptBuilder`: the one fenced block of the node's `promptSource`, with `<branch>`, `<fix_plan_path>`, `<fix_finding_dir>`, `<ui_test_index>` and `<ui_test_files_dir>` replaced in one pass; `<K>` stays literal. The given pairs follow it, rendered by `host/agent_prompts.py` → `answered_pairs_text`, in every run of the drive. A missing `promptSource`, or another number of blocks, is a `ValueError` at construction.
- [ ] `UiTestPlanExecutor`, around an inner `Executor`. Before every run, a retry included: write the record with the round and `written` `null`, then return `plan_paths` to `HEAD` with `host/stale_review.py` → `restore_to_head`.
- [ ] After the run, reading the return through the sessions' `return_document`. `returned`: the two paths it names, absolute or repo-relative, must be the graph's and the index must be on disk, else `Failed("infra", …)` naming the cause; then record `plan_changes` as `written`. `questions` naming the index, under the same path check: leave the files. Everything else, `questions` with no index, `no_ui`, `blocker` and every `Failed` included: restore again and clear the record. The result itself passes on unchanged, and a `no_ui` narrates its `reason` on one line.
- [ ] The suite, over a real git repository under `tmp_path` and a fake inner executor: the exact prompt for rounds 1 and 2, with and without pairs; the plan a killed run left is gone before the next run starts; each ending above, with the files and the record it leaves; a writer that changed nothing is recorded with an empty `written`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_ui_test_plan_dispatch.py` passes.
- Every path outside `plan_paths` is byte-identical after each ending.
