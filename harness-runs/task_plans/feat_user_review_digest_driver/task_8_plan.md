### Task 8 — Add `run_review_digest_row`, with its re-entry rule and its unfinished paths

**Goal:** Make one call run a user-review round's digest row over the new graph, writing again whatever a stopped drive did not commit, and name the file an unfinished step may leave modified.

**Depends on:**

- Task 1: `cli/templates/scripts/flows/user_review_clarification_digest.graph.json`, function nodes `write` (`write_clarification_digest`: `written` to `commit`, `nothing` and `not_written` to `tick`), `commit` (`commit_clarification_digest`, atomic with `write`; `not_committed` to `tick`) and `tick` (`tick_clarification_digest`), terminal `digest_end`.
- Task 6: `records/ledger.py` → `REVIEW_DIGEST_ENTRY` (`"R5c"`).
- Task 7: `host/clarification_digest_step.py` → `ClarificationDigestFunctions(*, repo_root, main_repo, state_dir, branch, home, narrate, observations, entry=…, leave_clean=…)`.

**Why the re-entry rule is needed.** A GitHub job's next checkout has the saved walk but not the uncommitted digest, so a walk continued at `commit` would tick `R5c` with no digest. A walk continued at `tick` would also miss a question asked since. So while `HEAD`'s ledger keeps `R5c` open, a saved `Call` at either node starts the walk again at `write`, which adds only the blocks the file on disk lacks. With `R5c` resolved in `HEAD` the walk continues where it is, finds nothing to commit, and writes nothing.

**Where this task stops.** Whether the row runs, where the drive hands off, and handing the unfinished paths to the setup row's `check_tree` are Task 11's. The new row needs no active round of its own: the digest is per branch.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_digest_flow.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py` (new)
- `devscene-flow-host/tests/test_review_digest_run.py` (new)

**Work:**

- [ ] **The flow name.** `host/review_digest_flow.py` holds `REVIEW_DIGEST_FLOW: Final = "user_review_clarification_digest"` and imports nothing from `devscene_flow_host`, with `host/review_observations_flow.py`'s docstring form.
- [ ] **The runner.** `host/review_digest_run.py` → `run_review_digest_row(request: RowRequest, *, worked_in_this_drive: bool) -> RowOutcome`. When `host/single_row.py` → `uncommitted_call` holds over `"commit"` or over `"tick"` with `REVIEW_DIGEST_ENTRY`, it discards this flow's walk alone (`host/graph_change.py` → `discard_walk`) and narrates `REWRITE_LINE: Final = "D: the drive stopped before the clarification digest was committed; running the step again"`. Then `run_single_row` with `ClarificationDigestFunctions(…, home=request.environ.get("HOME"), entry=REVIEW_DIGEST_ENTRY, leave_clean=True)`, the executor `RefusingExecutor("clarification digest")`, `host/clarification_digest_run.py` → `CLARIFICATION_DIGEST_PAUSE_PHASE` and `ALREADY_PARKED_NARRATION`, `reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE]` and `worked_in_this_drive`, so in a GitHub job `write` goes out whatever the time left only when no row ran before it in this drive.
- [ ] **The unfinished paths.** In the same module, `unfinished_digest_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]`: `(clarification_digest_path(state_dir, branch),)` while the ledger `HEAD` holds has `REVIEW_OBSERVATIONS_ENTRY` resolved and `REVIEW_DIGEST_ENTRY` open, else `()`, a `HEAD` with no ledger included, as `host/review_statistics_run.py` → `unfinished_statistics_paths` does for its file. The docstring names the accepted cost: in that window a person's uncommitted edit of the digest cannot be told from the step's own.
- [ ] **`test_review_digest_run.py`**, over the real graph, planted as `tests/test_review_observations_run.py` plants its row, every expected value a literal: a drive that writes, makes one `--artifact clarification-digest --flip R5c --push` call and ends `handed_off`; no question, one `--artifact ledger-flip --entry R5c --push` call and no digest file; a refused commit that goes to the tick; a refused tick that parks, raised by `user_review_clarification_digest tick`, its answer re-running the tick alone; a saved `Call` at `commit`, and one at `tick`, with `R5c` open in `HEAD`, each narrating `REWRITE_LINE` and committing each block once, also after the uncommitted digest is removed; the same at `commit` with `R5c` `[x]` in `HEAD` writing nothing and narrating no rewrite; a STOP before `write` naming `/devscene:branch-start-user-review-fix-autonomous`; and `unfinished_digest_paths` for `R5o` open, `R5o` resolved with `R5c` open, both resolved, and no committed ledger. The file opens *"The rule this file exists to enforce"* and leaves the phase table to `tests/test_phases.py` and `tests/test_engine_run.py`, and whole drives to `tests/test_user_review_digest_drive.py` and `tests/test_user_review_digest_interruptions.py`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_digest_run.py` passes.
- `git grep -n "devscene_flow_host" -- devscene-flow-host/src/devscene_flow_host/host/review_digest_flow.py` shows no import.
