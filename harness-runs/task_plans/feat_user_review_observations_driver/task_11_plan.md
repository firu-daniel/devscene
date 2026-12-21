### Task 11 — Add `run_review_observations_row`, with its re-entry rule

**Goal:** Make one call run a user-review round's observations row over the new graph, for the active round, never committing a closing block a stopped drive wrote but did not commit, and never writing again once the step's commit has landed.

**Depends on:**

- Task 1: `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`, function nodes `write` (`write_closing_observations`), `commit` (`commit_observations`, atomic with `write`) and `tick` (`tick_observations`), terminal `observations_end`.
- Task 6: `records/ledger.py` → `REVIEW_OBSERVATIONS_ENTRY` (`"R5o"`).
- Task 10: `host/observations_step.py` → `ObservationsFunctions(*, repo_root, main_repo, state_dir, branch, narrate, observations, entry=…, review_round=…)`.

**Why the re-entry rule is needed.** A held closing block lives only in the drive that wrote it: `finish` leaves it out of the drive-end commit, the record never carries it, and the next `start` drops an uncommitted one from disk (Task 8). A saved walk at `commit` would therefore commit a file without the block. So a saved `Call` at `commit` while `HEAD`'s ledger keeps `R5o` open starts the walk again at `write`, as the round's statistics row does (`host/review_statistics_run.py` → `_uncommitted_write`, `REWRITE_LINE`). With `R5o` resolved in `HEAD`, the commit landed: the walk continues at `commit`, which finds nothing to commit, and nothing is written again.

**Where this task stops.** Whether the row runs, and where the drive hands off, are Task 13's phase-table row. The setup row's tree check already leaves the observations file out (`host/setup_functions.py`), so no interrupted path is owed.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_observations_flow.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/review_observations_run.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/review_statistics_run.py`
- `devscene-flow-host/tests/test_review_observations_run.py` (new)

**Work:**

- [ ] **The flow name.** `host/review_observations_flow.py` holds `REVIEW_OBSERVATIONS_FLOW: Final = "user_review_improvement_observations"` and imports nothing from `devscene_flow_host`, with `host/review_statistics_flow.py`'s docstring form, so `host/phases.py` can import it without reaching `host/call_failures.py`.
- [ ] **One home for the re-entry test.** `host/single_row.py` gains `uncommitted_call(request: RowRequest, node: str, entry: str) -> bool`: the row's saved walk is a `Call` at `node`, and `entry` is not resolved in the ledger `HEAD` holds (`read_committed_ledger_entries`), no line counting as open; a walk the store cannot read is `False`. `host/review_statistics_run.py` → `_uncommitted_write` is replaced by `uncommitted_call(request, COMMIT_NODE, REVIEW_STATISTICS_ENTRY)` with its behaviour unchanged. Both docstrings say so.
- [ ] **The runner.** `host/review_observations_run.py` → `run_review_observations_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`. The round is `records/review_rounds.py` → `active_review_round`; none is `RecordError(NO_ROUND.format(branch=…))`, `NO_ROUND: Final = "no user-review round is active on '{branch}'"`. When `uncommitted_call(request, COMMIT_NODE, REVIEW_OBSERVATIONS_ENTRY)`, it discards this flow's walk alone (`host/graph_change.py` → `discard_walk`) and narrates `REWRITE_LINE: Final = "D: the closing observations written before the drive stopped were not committed; writing them again"`. Then `run_single_row` with `ObservationsFunctions(…, entry=REVIEW_OBSERVATIONS_ENTRY, review_round=<round>)`, the executor `RefusingExecutor("observations")`, `host/observations_run.py` → `OBSERVATIONS_PAUSE_PHASE` and `ALREADY_PARKED_NARRATION`, `reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE]`, and `worked_in_this_drive`, so in a GitHub job `write` goes out whatever the time left only when no row ran before it in this drive. The docstring states the rule and what it leaves to `host/engine_run.py` and `host/observations_step.py`.
- [ ] **`test_review_observations_run.py`**, over the real graph, a round planted under `tmp_path` with a stub wrapper as `tests/test_review_statistics_run.py` plants one, each expected value a literal: a drive that writes, commits once with `--flip R5o` and ends `handed_off`; a refused commit that goes to the tick and ends `handed_off`; a refused tick that parks at `tick`, raised by `user_review_improvement_observations tick`, and its answer re-running the tick alone; a saved `Call` at `commit` with `R5o` open in `HEAD` narrating `REWRITE_LINE` and committing one block; the same with `R5o` `[x]` in `HEAD` writing nothing and narrating no rewrite; a STOP before `write` naming `/devscene:branch-start-user-review-fix-autonomous`; no active round raising the exact `NO_ROUND` message. Cases for `uncommitted_call` itself: a `Call` at another node, an `End`, an unreadable walk and a resolved entry are each `False`. The file opens with the header `.claude/context/conventions.md` → `## The testing bar` requires, a module docstring opening *"The rule this file exists to enforce"*: one call runs the active round's observations row over the real graph and writes once per round; a saved `Call` at `commit` with `R5o` open in `HEAD` restarts at `write`, and with `R5o` resolved nothing is written again. Under *"Deliberately not covered"* it names the phase-table row and the resolved check (`tests/test_phases.py`, `tests/test_engine_run.py`, Task 13) and whole drives and their interruptions (`tests/test_user_review_observations_drive.py` and `tests/test_user_review_observations_interruptions.py`, Tasks 14 and 15).

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_observations_run.py` passes.
- `git grep -n "_uncommitted_write" -- devscene-flow-host/src` prints nothing.
- `git grep -n "^from devscene_flow_host\|^import" -- devscene-flow-host/src/devscene_flow_host/host/review_observations_flow.py` prints no `devscene_flow_host` import.
