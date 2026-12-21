### Task 7 — Read a round's commits, its unit commits and its review file's path

**Goal:** Give the flow host three record readers the round's closing observations are derived from: the commits of one user-review round, the unit commits among them under the two labels a round commits its units with, and the repo-relative path of round `n`'s review file.

**The round's commits, and why they are the scope.** A round's unit labels repeat: every round has a `User review finding 1`, and a round's test fixes commit as `Test fix K`, as a task run's do (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_unit_label`: kind `user_review` → `User review finding $k`, kind `test_fix` → `Test fix $k`, both with the record token `Finding $k`). A round's commits are therefore the branch commits from the oldest one that changes the round's review file, that one included, to `HEAD`: the round starts when that file lands, and every earlier commit is the task run's or an earlier round's.

**Where this task stops.** It reads values and decides nothing with them; Task 9 derives the round's conditions from them. `read_unit_commits` keeps exactly the labels and results it returns today, because `devscene-run-report`'s run-summary reader imports it (`devscene-run-report/src/devscene_run_report/records/task_run_review.py` → `_dispositions`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`
- `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py`
- `devscene-flow-host/tests/test_unit_commits.py`
- `devscene-flow-host/tests/test_review_rounds.py`

**Work:**

- [ ] **The round's review file.** In `records/review_rounds.py`, `round_review_path(state_dir: str, branch: str, number: int) -> str` is `f"{state_dir}/{REVIEWS_DIRECTORY}/{branch}_review{round_suffix(number)}.md"`, so round 1's is `review_path`'s and a number below 1 is `round_suffix`'s `ValueError`. The docstring names it.
- [ ] **The round's commits.** In `records/unit_commits.py`, `commits_from(commits: BranchCommits, rel: str) -> tuple[BranchCommit, ...]` returns, in the order `read_branch_commits` gives them, the commits from the oldest one whose `paths` holds `rel`, that one included. When none holds it, it raises `RecordError(f"no commit in {commits.base}..HEAD changes '{rel}'")`.
- [ ] **The round's unit commits.** `USER_REVIEW_FINDING_LABEL: Final = "User review finding"` beside the other labels. `round_unit_commits(commits: Sequence[BranchCommit]) -> tuple[UnitCommit, ...]` keeps the commits whose subject is a `User review finding <id>` or a `Test fix <id>` unit subject, each with its record read as `read_unit_commits` reads it, the token word `Finding` for both. `read_unit_commits` and `round_unit_commits` share one subject-and-record parser in the module, so neither restates `_record`; `read_unit_commits`'s labels, order and fields are unchanged. The docstring's rule names both readers and `commits_from`, and its *"Deliberately not covered"* keeps `QA finding` and says a `User review finding` is read only by `round_unit_commits`.
- [ ] **`test_review_rounds.py`.** `round_review_path` for rounds 1 and 3, and its `ValueError` for 0, each expected value a literal.
- [ ] **`test_unit_commits.py`**, over a repository planted under `tmp_path` as the suite already plants one: `commits_from` starts at the first commit that adds the file and includes it; a later commit that changes it again moves nothing; a file no commit changes is the exact `RecordError` message. `round_unit_commits` reads `fix: User review finding 2 — Centre the button` with the body line `record disposition of Finding 2 — the layer is not reachable` as label `User review finding 2` with that disposition, `chore: Test fix 1 — Fix the flaky case` with `mark Finding 1 done — the index only` as label `Test fix 1` with that staged set, and leaves out a `Task 1` commit. `read_unit_commits` over the same history leaves out the `User review finding 2` commit.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_unit_commits.py` and `… test tests/test_review_rounds.py` pass.
- `git diff -- devscene-flow-host/src/devscene_flow_host/records/unit_commits.py` leaves `_TOKEN_WORDS`' existing keys and `read_unit_commits`' signature as they were.
