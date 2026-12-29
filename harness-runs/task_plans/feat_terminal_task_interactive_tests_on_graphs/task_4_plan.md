### Task 4 — Keep a round's results between two calls

**Goal:** What the testers of the round at work answered is kept in a file beside the walk, so that a call, a stop or a cut session loses no result, and nothing changed since counts as one.

**Depends on:** Task 3: `read_test_round` answers a `TestRound` with `number` and `open_tests`; `test_index_path` and `test_round_folder` name the files.

**Where this task stops.** Task 8 stores a tester's answer. Task 11 picks tests, commits passes and ends rounds by this record.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_results.py` (new)
- `devscene-flow-host/tests/test_test_results.py` (new)

**Work:**

- [ ] `TestResult`, frozen: `outcome` is `PASS`, `FAIL` or `blocked`; `files` maps the repo-relative path of the test's index, and for `FAIL` of every finding file that index points to, to the SHA-256 of its bytes; `cause` is a blocked test's cause, else `None`.
- [ ] `RoundResults`, frozen: `round`, `results` by test id, `passed`, the ids of the tests whose pass this round committed, and `current`, the id of the test whose tester is out or due, or `None`.
- [ ] `RoundResultsStore(repo_root, state_dir, branch)` over `<stateDir>/.flow_walker_state/test_results/<quote(branch, safe="")>.json`, written whole through `replace_file` while `RefusalStore`'s lock is held, as `host/started_round.py` does. A missing file and one that does not decode both read as `None`.
- [ ] `standing_results(repo_root, held, test_round) -> RoundResults`: what still counts. It is empty for `None` and for another round's record. It drops the result of a test that is not open any more, and one of whose files is missing or has other bytes; such a test is run again. A `PASS` whose test is ticked by now moves to `passed`, so a call killed right after the commit loses no count. `current` is kept only while its test is open and has no result.
- [ ] The suite: a round trip of each outcome, each reason a result is dropped, a record of an older round, and a file that is not JSON.

**Verification:**

- A `FAIL` whose finding file was edited after the tester returned is dropped, so its test runs again and the edited file is never taken for the tester's.
- Every write stays inside `.flow_walker_state/test_results/`.

**Deviations from plan:**

- `RoundResultsStore.write` and `clear` take `RefusalStore`'s lock themselves, as `host/docs_progress.py`'s store does, where `StartedRoundStore` leaves it to its caller. Tasks 8 and 11 must not hold that lock around them: it is not re-entrant. The lock's own file, `round_refusals/<branch>.json.lock`, is the one write outside `test_results/`.
- **Assumption:** `standing_results` leaves out of `passed` a test that is open again, so that one test never counts both as passed and by a new result. Reversible: it is one filter, and no step of the flow reopens a committed pass.
- **Assumption:** a `PASS` whose test is no longer open moves to `passed` even when one of its files changed since, because the test is ticked and does not run again. Reversible: it is one condition.
