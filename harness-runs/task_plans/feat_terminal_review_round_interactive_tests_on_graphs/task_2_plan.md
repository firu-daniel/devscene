### Task 2 — Read the test rounds of one user-review round

**Goal:** `records/ui_test_rounds.py` tells which interactive-test rounds belong to a given user-review round, so that nothing the task run's tests or an earlier user-review round's tests left on the branch is counted, reused or overwritten.

**Why a new reader.** `read_test_round` counts the failed rounds from folder 1 up to the first folder without a committed merged index. On a branch with older test rounds that is wrong in three ways: older failures would count, a last round that passed has a folder but no merged index, so its folder would be used again, and an older list with an open finding would be handed out.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py`
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/tests/test_ui_test_rounds.py`
- `devscene-flow-host/tests/test_ledger.py`
- `devscene-flow-host/tests/test_test_results.py` (the new field in its `TestRound` literal)

**Work:**

- [ ] `git_tracked.py`: `committed_files(repo_root, rel, *, commit="HEAD")`, as `committed_file` already takes a commit. Its case goes beside the ones in `test_ui_test_rounds.py` that need it, through the reader below.
- [ ] `ledger.py`: `round_start_commit(repo_root, state_dir, branch, review_round) -> str | None`. It walks the commits of `HEAD`'s history that change the ledger, newest first, while the ledger each holds names `(engine: user_review, round <review_round>)` in its first line, and returns the last such commit. It is `None` when `HEAD`'s ledger is not that round's. The round's review file is no substitute: a newer review file may be committed while the round before it still tests.
- [ ] `ui_test_rounds.py`: `TestRound` gains `last_failed: int`, the number of the last failed round, `0` with none. `read_test_round` sets it to `failed`, and otherwise answers as before.
- [ ] `read_review_test_round(repo_root, state_dir, branch, review_round) -> TestRound`, and `failed_review_test_rounds(…same arguments…) -> int`, which reads no UI-test plan and is `0` where `round_start_commit` is `None`. For the first, no start commit is a `RecordError` naming the ledger. The rules:
  - A folder is `QA_REVIEW_FOLDER` with no suffix (1) or `_<n>`, `n` from 2. The base is the highest number whose folder holds a file in the tree of the start commit, `0` with none.
  - The round's own folders are those above the base that hold a file in `HEAD`. They may have gaps, since a session numbers by what is on disk.
  - `failed` counts the own folders with a merged index in `HEAD`, and `last_failed` is the highest of them. `fixing` is that index while `HEAD`'s copy has an open entry.
  - `number` is `last_failed` while `fixing` is set. Otherwise it is the highest own folder when that one has no merged index, since its passes were committed before the round ended, else one past the highest own folder, or past the base with none.
  - The open tests are read as `read_test_round` reads them.
- [ ] The cases in `test_ui_test_rounds.py`, one per rule: older failed rounds; an older last round that passed; an older list with an open finding; an own round with committed passes and no list; a gap; a review file of the next round committed before the older round's last test files; and a branch whose ledger is not that round's, for which `read_review_test_round` raises the `RecordError`, asserted by its exact message, and `failed_review_test_rounds` is `0`. In `test_ledger.py`: a ledger replaced by a later round's, and one that is not the round's.

**Verification:**

- The existing cases of `test_ui_test_rounds.py` pass with only the new field added to their expected values.
- The docstrings of the three modules state the new rules, that no bash reader of them exists, and what is left out: a shallow clone whose history starts after the round's ledger commit.

**Deviations from plan:**

- `git_tracked.py` also gains `commits_changing(repo_root, rel)`, the commits of `HEAD`'s history that change a path. `round_start_commit` needs it, and that module is where git is run with nothing the working copy's configuration names.
- `test_ui_test_rounds.py` has one case beyond the listed ones: folder numbers are compared as numbers, and only a suffix spelled as the harness spells it counts.
