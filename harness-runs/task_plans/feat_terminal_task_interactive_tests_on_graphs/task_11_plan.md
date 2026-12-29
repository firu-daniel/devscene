### Task 11 — Take the steps of a round that need no agent

**Goal:** `TestRoundFunctions` is the graph's function host: it decides where the run stands, picks the next test, has the server ready, commits a pass, ends a round, commits its findings and ticks `E`. Each function checks before it acts and is safe to run again.

**Depends on:** Task 3 `read_test_round`, `fixes_started` and the path functions, which give every file name of a round used here. Task 4 `RoundResultsStore`, `standing_results`. Task 5 `stop_dev_server`. Task 6 `ensure_dev_server`, answering `Ready`, `NotStarted` or `Halted`, or raising `DevServerStarting`. Task 7 `merged_index_text`. Task 9 `commit_test_pass`. Task 10 `note_blocked(observations, repo_root, state_dir, branch, *, test, cause)`, `note_unchecked_server(observations, repo_root, state_dir, branch)` and `note_rounds(observations, failed)`. Task 2 names the functions and outcomes used below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py` (new)
- `devscene-flow-host/tests/test_test_round_functions.py` (new)

**Work:**

- [ ] `resolve_test_round`: `passed` with no UI-test plan or no open test. With `fixing` set: `round_cap` when `failed` is 3 or more, no fix of that index has started, and no answered question of this flow names that index; else `fix`. Otherwise `run`. An answer that was archived counts too, so a run cut off after the answer is not asked again. `cap_answered` reads this with `records/round_parks.py` → `read_round_pairs` and the line `Test round: <index>`, which Task 12 writes into the question.
- [ ] `pick_test`: over `standing_results`, `uncommitted_pass` for an open test whose result is `PASS`; else `next`, with the first open test that has no result as `current`; else `done`. `start_dev_server`: `ready`, `not_started` with the cause as detail, or `interrupted`. An unchecked server is noted. `DevServerStarting` propagates.
- [ ] `commit_test_pass`, for the nodes `commit_pass` and `commit_open_pass` alike: takes the first test whose result in the record is still `PASS`, also when its tick is already on disk. It refuses, as `Failed("agent", …)` and for as long as it holds, when the UI-test index differs from `HEAD` in more than the tick of this test, since the commit takes that file whole. Then the commit, then the test's id moves from the record's `results` to its `passed`, which the merged index counts. `push_branch` is the function the other graphs use.
- [ ] `conclude_test_round`: stops the server first and notes each blocked test. `passed` with no `FAIL` among the results. Otherwise it writes the merged index and answers `failed`; a file already there that no commit holds is moved away through `set_aside`. `commit_test_findings`: `commit_review_file` over the merged index, whose `leave_out` list names every uncommitted path in the round's folder but the merged index and the files of the `FAIL` results. After it landed the round's record is cleared.
- [ ] `tick_interactive_tests`: `note_rounds`, then `flip_ledger_entry` and the `ledger-flip` commit for `E`. The suite covers each outcome of each function, each with a second run after its effect landed, over a planted git repository and a commit wrapper as the neighbouring suites plant one.

**Verification:**

- A passed test's commit holds the UI-test index and that test's index, and nothing else. A failed round's commit holds the merged index, the failed tests' indices and the finding files they point to, and nothing else.
- A round whose open tests are all blocked is `passed`, and those tests stay `[ ]`.
- `conclude_test_round` writes no index for a round without a `FAIL`.

**Deviations from plan:**

- **Assumption:** `commit_test_pass` and `commit_test_findings` also refuse, as `Failed("agent", …)`, while a file of the results they commit differs from what its tester left and no commit holds it. The plan names only the UI-test index. Without this, an edit made while a question is open would be committed as the tester's. Reversible: one check, `_check_files`.
- **Assumption:** `conclude_test_round` refuses, as `Failed("agent", …)`, when no test failed and an open test has neither a result that counts nor a `blocked` one. The plan's "`passed` with no `FAIL` among the results" would tick `E` over a test whose result was dropped because its file changed. Reversible: one check in `_judge`.
- **Assumption:** `conclude_test_round` leaves a merged index alone that already holds the text to write, so a second run makes no copy of the run's own file. Reversible: one comparison.
- `NotStarted.log` has no place in the outcome's detail, so `TestRoundFunctions.start_log()` gives it to the row, for Task 12's `not_started_park(cause, log)`.
