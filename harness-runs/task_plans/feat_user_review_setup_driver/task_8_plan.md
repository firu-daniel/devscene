### Task 8 — Add the round's checks to the setup functions

**Goal:** Provide the functions the user-review setup graph names: the review file check, the round's ledger and the working tree check.

**Depends on:**

- Task 6: in `records/review_rounds.py`, `active_review_round(repo_root, state_dir, branch) -> int | None` and `review_path(state_dir, branch) -> str`; in `records/git_tracked.py`, `modified_tracked_files(repo_root) -> tuple[str, ...]`; in `records/ledger.py`, `USER_REVIEW_ENGINE`.
- Task 7: in `host/ledger_creation.py`, `write_round_ledger(repo_root, state_dir, branch, *, phases, remote_skipped, digest) -> bool`, which writes or replaces the ledger and returns `True`, or returns `False` untouched when it is already this round's.

**Where this task stops.** It answers outcomes. Turning `missing` and `modified` into questions is Task 9's. The seven screen functions already take an engine and need no change.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/test_setup_functions.py`

**Work:**

- [ ] `CHECK_REVIEW_FILE = "check_review_file"`: `present` when `active_review_round` finds a round, else `Completed("missing", <review_path>)`. It has no effect.
- [ ] `write_ledger` for the `user_review` engine: `written` when `write_round_ledger` returns `True`, `present` when it returns `False`, with the same arguments `_create_ledger` passes today. An empty `graph_files` stays the same `RecordError`, and a `RecordError` stays `Failed("agent", …)`. The `task` engine's path is unchanged.
- [ ] `CHECK_TREE = "check_tree"`, with `UNMODIFIED_OUTCOME = "unmodified"` and `MODIFIED_OUTCOME = "modified"`: `modified` with the paths joined by newlines, else `unmodified`. Leave out the two files the drive itself commits when it ends: the branch's improvement observations file and its run reports record (`records/run_reports.py` → `run_reports_path`). The screen's reviewer session is noted in the observations file before this check runs, so counting that file would park a clean round. A `RecordError` is `Failed("agent", …)`.
- [ ] Add both functions to `SETUP_FUNCTIONS` and to the module docstring's rule.
- [ ] Tests: each outcome above; a replaced task ledger and an untouched same-round ledger through `write_ledger`; an untracked file in the state directory is `unmodified`; a modified observations file alone is `unmodified`; a modified source file is `modified`, naming it.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_setup_functions.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.
