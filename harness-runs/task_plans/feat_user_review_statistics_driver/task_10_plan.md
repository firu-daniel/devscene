### Task 10 — Add `run_review_statistics_row`, with its re-entry rule and the paths it leaves

**Goal:** Run a round's statistics graph once per drive. A walk stopped between the writer and its commit writes the file again rather than committing a file the next checkout may not hold, and a walk whose commit landed never writes it again. This task also names the file a stopped drive may leave modified.

**Depends on:**

- Task 1, the graph `user_review_branch_statistics`: `write` dispatches `statistics-plan-writer`, `written` to `commit`, `not_written` and `error` to `tick`; `commit` runs `commit_statistics`, flagged `atomicWithPredecessor` so that PAUSE and the time budget never stop the drive between `write` and `commit` while STOP and the kill switch still do; `tick` runs `tick_statistics`; each function's `error` binds `<ask>` resuming at itself; the terminal `statistics_end`.
- Task 5, after which `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.1 Update the branch-statistics file (post-user-review)` holds exactly one fenced block. `CorePromptBuilder` cuts it and fills `<branch>` and `<state_dir>`.
- Task 8, `records/ledger.py` → `REVIEW_STATISTICS_ENTRY` (`"R5s"`); the round's Run gates entry is `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`).
- Task 9, `host/statistics_step.py` → `StatisticsFunctions(…, entry, artifact, require_change)`, `STATISTICS_UPDATE_ARTIFACT` (`"statistics-update"`) and `statistics_path(state_dir, branch)`, and `host/statistics_run.py` → `statistics_executor(request, sessions)`, `STATISTICS_PAUSE_PHASE` (`"D"`) and `ALREADY_PARKED_NARRATION`.

**Where this task stops.** It does not decide whether the row runs or where the drive hands off, and it does not wire the paths into the setup row's tree check; both are Task 13's, which imports `REVIEW_STATISTICS_FLOW`, `run_review_statistics_row` and `unfinished_statistics_paths` from this module. The end-to-end drives are Tasks 14 and 15.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_statistics_run.py` (new)
- `devscene-flow-host/tests/test_review_statistics_run.py` (new)

**Work:**

- [ ] **The runner.** `REVIEW_STATISTICS_FLOW: Final = "user_review_branch_statistics"`. `async run_review_statistics_row(request: RowRequest) -> RowOutcome` is `host/single_row.py` → `run_single_row` with `StatisticsFunctions(entry=REVIEW_STATISTICS_ENTRY, artifact=STATISTICS_UPDATE_ARTIFACT, require_change=True, …)` over the request's worktree, main checkout, state directory, branch, narrator and observations, the executor `statistics_executor`, the pause phase `STATISTICS_PAUSE_PHASE` and `ALREADY_PARKED_NARRATION`, all imported, never restated.
- [ ] **The re-entry rule**, checked before `run_single_row`. When the row's saved walk (`host/walking.py` → `open_walker`, `host/re_entry.py` → `current_step`; a walk the store cannot read counts as none) is a `Call` at the node `commit`, and `REVIEW_STATISTICS_ENTRY` is open or has no line in the ledger `HEAD` holds (`read_committed_ledger_entries`), discard the walk (`host/graph_change.py` → `discard_walk` for this flow alone). Narrate `REWRITE_LINE: Final = "D: the branch statistics written before the drive stopped were not committed; writing them again"`. `run_single_row` then starts at `write`. Every other saved walk keeps `run_single_row`'s own entry: a `Call` at `commit` with the entry resolved in `HEAD`, which finds the commit landed, a `Call` at `tick`, and a park.
- [ ] **The paths a stopped drive leaves.** `unfinished_statistics_paths(repo_root, state_dir, branch) -> tuple[str, ...]` is `(statistics_path(state_dir, branch),)` when the ledger `HEAD` holds has `RG` resolved and `R5s` open, and `()` otherwise, a `HEAD` with no ledger included.
- [ ] **The docstring.** *"The rule:"* states the three items above. *"Deliberately not covered"* names whether the row runs and where the drive hands off (`host/engine_run.py`), the writer's log lines and the commit (`host/statistics_step.py`), and the setup row's use of the paths (`host/engine_run.py` → step 3).
- [ ] **`test_review_statistics_run.py`**, over the shipped graph, the real `plugin/`, `fake_planning_agent.py` and stub scripts, as `tests/test_statistics_run.py` builds its run. Set `PD_BACKOFF_SECS=0`. Cases:
  - written and committed, the writer's prompt asserted as the literal `Update branch statistics. Branch: feat_x. Story index: <state>/story_plans/feat_x_story_plan.md. User reviews: all <state>/user_reviews/feat_x_review*.md. Output: <state>/branch_statistics/feat_x/statistics.md.`, with the fixture's own state directory in place of `<state>`;
  - `not_written`; a return that fails its schema on every attempt; `written` with the file left as `HEAD` holds it. Each ticks `R5s` alone and writes no question file;
  - a saved `Call` at `commit` with `R5s` open in `HEAD`: the writer is dispatched again, `REWRITE_LINE` is narrated, and one statistics commit lands;
  - a saved `Call` at `commit` with `R5s` `[x]` in `HEAD`: no writer session, the wrapper answers exit `3`, and the drive ends `handed_off`;
  - a saved `Call` at `tick`: the tick runs with no writer session;
  - STOP before `write`: no writer session;
  - `unfinished_statistics_paths` for `RG` `[x]` and `R5s` open, `RG` open, `R5s` `[x]`, and no committed ledger.

**Verification:**

- `tests/test_review_statistics_run.py` passes, with every expected line, prompt and wrapper argument written as a literal.
- The writer's session count in every case is read from the fake agent's call log, never inferred from the log text.
- The module imports neither `engine_run.py` nor `phases.py`.
