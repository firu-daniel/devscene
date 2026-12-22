### Task 5 — Read which round it is and which commits and additions are its own

**Goal:** Give every reader of a round's facts one boundary, so nothing from the task run or an earlier round is counted: the commit that wrote this round's ledger.

**Depends on:** Task 1, which adds `parse_ledger_header(text) -> LedgerHeader | None` to `devscene_flow_host.records.ledger`; Task 2, which puts `digested_indices(text) -> frozenset[int]` in `devscene_flow_host.records.digest_keys`; and Task 4, which adds the module `records/phase_ledger.py`.

**Why this boundary.** The round's Done summary counts observations and clarifications from the newest `chore: Add flow-progress ledger for <branch>` commit (`plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override I, **D.2 Done summary.**). The figures must equal it. Every fix, test fix, UI-test plan update and statistics commit of a round comes after that commit.

### Targets

- `devscene-run-report/src/devscene_run_report/records/review_round_scope.py` (new)
- `devscene-run-report/tests/test_review_round_scope.py` (new)

**Work:**

- [ ] `read_round_number(repo_root, state_dir, branch) -> int`: the round of the ledger on disk. A missing ledger, a task ledger and an unreadable header are each a `RecordError` naming the file.
- [ ] `RoundScope(repo_root, config, branch, number)`, a class that reads git once and lazily:
  - `commits`: the branch's commits after the start commit, oldest first, from `records/unit_commits.py` → `read_branch_commits`. The start commit is the newest one in that range whose subject is exactly `chore: Add flow-progress ledger for <branch>`. No such commit is a `RecordError`. So is a start commit whose own ledger is not round `number`'s, read with `committed_file(…, commit=<sha>)` and `parse_ledger_header`; its message says which round the newest ledger write is for.
  - `paths`: every path those commits change.
  - `has_subject(subject: str) -> bool` over those commits.
  - `text_at_start(rel) -> str` and `text_now(rel) -> str`: the file at the start commit and at `HEAD`, `""` where that commit does not hold it, and a `RecordError` where it is not UTF-8.
- [ ] `added_headings(scope, rel, prefix) -> int`: the lines opening `prefix` at `HEAD` less those at the start, never below 0. `added_entries(scope, rel) -> str`: the text at `HEAD` from its *k*-th `## ` line on, where *k* is one more than the count of such lines at the start, `""` when there is none. `added_digest_keys(scope, rel) -> int`: how many of `digested_indices` at `HEAD` are not in the start's.
- [ ] Tests, in repositories planted under `tmp_path` with `repo_fixtures.git`: a branch with a task run and two rounds, where each round's scope holds only its own commits; no ledger commit; a newest ledger commit of another round; an observations file that a round extends, leaves alone or creates; a digest extended once with bare `## question_<n>` blocks and once with `## question_<n> — <text>` blocks, both counted, a quoted `## question_9` not counted.

**Verification:**

- The docstring names the writer of the subject, `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`, and says no bash reader of this boundary exists.
- Every git call goes through `devscene_flow_host.records`.
- The new test file passes.
