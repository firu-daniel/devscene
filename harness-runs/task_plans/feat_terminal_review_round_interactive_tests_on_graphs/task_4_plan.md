### Task 4 — Note a round's problems and keep what the user is told

**Goal:** A blocked test and a dev server that could not be checked reach the observations of the user-review round they happened in, once each. A record keeps both until the round's end, so that whichever session ends the round can tell the user.

**Depends on:** Task 2: `round_start_commit(repo_root, state_dir, branch, review_round) -> str | None`, the commit that began the round.

**Where this task stops.** Task 5 calls these functions. Task 10 prints `report_lines`. Three or more failed rounds are Task 11's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/round_test_report.py` (new)
- `devscene-flow-host/tests/test_test_observations_host.py`
- `devscene-flow-host/tests/test_round_test_report.py` (new)

**Work:**

- [ ] `note_blocked` and `note_unchecked_server` take `review_round: int | None = None`. With one:
  - the heading ends in ` in user-review round <n>`, such as `UI test 3 was blocked in user-review round 2`. `Observations.add_once` compares headings over the whole branch file, so without the number an entry of the task run or of an earlier round would keep this round's out;
  - the notes looked at are that round's own, `read_session_notes(…, review_round)`.

  Without one, nothing changes.
- [ ] `round_test_report.py`: `RoundTestReportStore(repo_root, state_dir, branch, review_round)` over `<stateDir>/.flow_walker_state/test_reports/user_review_<n>/<quoted branch>.json`, written whole under `RefusalStore`'s lock, as `host/test_results.py` does. The document has `version`, `start` (the round's start commit), `blocked` (cause by test number) and `unchecked_server`. A file that is missing, does not decode or has another `start` reads as nothing to tell, so a branch created again under the same name shows no old report.
- [ ] Its writers: `set_blocked(causes: Mapping[int, str])` replaces the blocked tests, since every test round runs the open ones again; `set_unchecked_server()` sets the flag for the rest of the round. Neither changes the other's part.
- [ ] `report_lines(repo_root, state_dir, branch, review_round) -> tuple[str, ...]`: one line per blocked test that is still open in the UI-test plan index, `interactive test <T> is still blocked: <cause>`, by number, then for the flag `the dev server of the interactive tests could not be checked: the process table could not be read`. Where the index cannot be read, every recorded test is named.

**Verification:**

- With `UI test 3 was blocked` already in the branch file from the task run, round 1's entry for test 3 is added, and added once when two sessions note it.
- A test blocked in one test round and passed in the next is not in `report_lines`. Neither is one the user ticked by hand.
- The existing cases of `test_test_observations_host.py` pass unchanged.

**Deviations from plan:**

- **Assumption:** While the ledger `HEAD` holds is not the round's, `round_start_commit` is `None` and the plan does not say what a writer does. `set_blocked` and `set_unchecked_server` then write nothing, since no later read could match the record. Reversible: one early return in `RoundTestReportStore._write`.
