### Task 6 — Read a round's records and the working copy's modified files

**Goal:** Add the readers the start of a round needs: the active round, the ledger's header, its screening records, and the modified tracked files.

**Where this layer stops.** Readers return values and decide nothing. Which ledger is replaced is Task 7's, and what parks is Task 8's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/tests/test_review_rounds.py` (new), `devscene-flow-host/tests/test_ledger.py`, `devscene-flow-host/tests/test_git_tracked.py`

**Work:**

- [ ] `review_rounds.py`: `active_review_round(repo_root: Path, state_dir: str, branch: str) -> int | None`. It reads `<state_dir>/user_reviews/` as `hr_run_ledger_state` does (`cli/templates/scripts/lib/harness-run-lib.sh`): `<branch>_review.md` is round 1, and `<branch>_review_<n>.md` with an all-digit `<n>`, read base 10, is round `n`. It returns the highest, or `None` with neither. A fix-plan file and another branch's review are never counted. Add `review_path(state_dir: str, branch: str) -> str`, the repo-relative path of round 1's file, and the directory name as a `Final`.
- [ ] `ledger.py`: `TASK_ENGINE = "task"` and `USER_REVIEW_ENGINE = "user_review"`, a frozen `LedgerHeader(engine: str, round_number: int | None)`, and `read_ledger_header(repo_root, state_dir, branch) -> LedgerHeader | None`. It reads the first line as `hr_ledger_phases` does: `(engine: task)` has no round, and `(engine: user_review, round <n>)` has an all-digit one. Any other first line is `None`. A missing ledger is the module's `_missing` error.
- [ ] `ledger.py`: `read_screened_lines(repo_root, state_dir, branch) -> tuple[str, ...]`, every line of exactly the form `  - screened: <path> sha256=<64 lowercase hex>`, wherever it sits, in file order, a repeated line once. That form is what `prompt-injection-screen.sh plan` reads back.
- [ ] `git_tracked.py`: `modified_tracked_files(repo_root) -> tuple[str, ...]`, sorted, the tracked paths that differ from `HEAD`. Start from `uncommitted_changes`. Leave out untracked files (`ls-files --others --exclude-standard`), paths in `stored_as_committed`, and paths in `filtered_paths`, which cannot be judged without running a filter and which the commit wrapper refuses anyway. A new file that is staged counts as tracked. It runs outside the sandbox over a copy whose `.git/config` a session may have edited, so it uses only the module's inert git calls, never `git status` or `git diff`. Say so in the docstring's list of such readers.
- [ ] Tests, every expected value a literal. Rounds: none, round 1 only, rounds 1, 2 and 10 (10 wins), a fix-plan file and another branch's review ignored. Header: both engines, a malformed line, a missing file. Screened lines: under `P0` and under `R0`, a near-miss ignored, a duplicate once. Modified files: modified, deleted and staged-new found; untracked, ignored and line-ending-only differences not found.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_review_rounds.py`, and the same command for `tests/test_ledger.py` and `tests/test_git_tracked.py`, each pass.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.
