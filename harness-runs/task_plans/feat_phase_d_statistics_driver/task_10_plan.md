### Task 10 — Add `host/statistics_step.py`: the writer's log lines, the commit and the tick

**Goal:** Write the two functions the statistics graph names and the executor wrapper that logs why a writer produced nothing, so that no failure of this step ever parks the run.

**Depends on:**

- Task 1, the graph `task_branch_statistics`. `write` dispatches `statistics-plan-writer`: `written` goes to `commit`, `not_written` and `error` to `tick`. `commit` runs `commit_statistics`, with outcomes `committed`, `not_committed` (to `tick`) and `error`. `tick` runs `tick_statistics`, with outcomes `committed`, `landed_wrong` and `error`.
- Task 7, which gives `records/ledger.py` → `STATISTICS_ENTRY` (`"Ds"`) and lets `flip_ledger_entry` take it.

**Where this task stops.** It runs no walk and writes no park. Task 11 builds the walk, the signals and the exits. The prompt is `host/agent_prompts.py` → `CorePromptBuilder`'s, unchanged.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/statistics_step.py` (new)
- `devscene-flow-host/tests/test_statistics_step.py` (new)

**Work:**

- [ ] **`StatisticsExecutor(inner, *, graph, documents, narrate, observations)`**, a `graphscene.Executor`. It narrates the node's `heartbeat`, runs `inner`, and returns the result unchanged. Before returning it logs a cause, at once, so a drive stopped right after still has it in the log:
  - `not_written`: `D: no branch statistics: <cause>`, the return document's `cause` string from `documents(node)`, with line breaks flattened, plus one `silent-failure` observation;
  - any `Failed` but `undelivered`: `D: the statistics writer failed: <reason>`, once per attempt. `NodeSessions` already records its observation.
- [ ] **`commit_statistics`.** The file is `<state_dir>/branch_statistics/<branch>/statistics.md`.
  - A missing file is `Completed("not_committed")` before any effect, logged `D: the branch statistics were not committed: the writer returned written and wrote no <path>`.
  - Otherwise it makes one call, `commit_artifact(wrapper, worktree, "statistics", flip=STATISTICS_ENTRY, push=True)`, so the file, the tick and the push go together. A ref lock is retried here, up to `MAX_ATTEMPTS` with `backoff_seconds()` between, as `host/graph_change.py` → `_record` does.
  - A commit as asked, or the wrapper's nothing-to-commit, is `committed`, logged `D: branch statistics committed: <sha> <subject>`.
  - Any other `CommitPointError`, a `RecordError`, or a `landed_wrong_reason` is `not_committed`, logged with its cause and observed as `silent-failure`. It never returns `Failed` for a refused commit, because the task prompt decides that this step never blocks the run.
- [ ] **`tick_statistics`.** `flip_ledger_entry` for `STATISTICS_ENTRY`, then always the `ledger-flip` commit with `entry=STATISTICS_ENTRY` and `push=True`, mapped by `commit_outcome` and `commit_failure`, as `RunGatesFunctions._flip` does for `G`. `committed` is logged `D: ledger entry Ds ticked: <sha> <subject>`. A refused tick is a real failure and routes to the graph's `<ask>`: an entry nobody could tick would repeat the step.
- [ ] **The host and the push line.** `StatisticsFunctions` provides both functions, its table `STATISTICS_FUNCTIONS` mapping each to `committed`; an unknown function is a `LookupError`. The wrapper comes from the main checkout. A `pushed:` value that is present and not `yes` is logged `D: the push did not land: <value>` and changes no outcome; `failed` also adds a `silent-failure` observation.
- [ ] **`test_statistics_step.py`**, over planted scripts and a stub inner executor, one case per clause above, each asserting the exact log line and the wrapper's arguments. Include a ref lock that clears on the second call, one that never clears, and a tick re-run with the entry already `[x]` but uncommitted. Set `PD_BACKOFF_SECS=0`.

**Verification:**

- `tests/test_statistics_step.py` passes.
- No path through `commit_statistics` returns a `Failed`.
- The module imports neither `run_gates.py`, `engine_run.py` nor `phases.py`.
