### Task 12 — Ask the user when the tests cannot go on

**Goal:** Each way the interactive tests stop with a question has a text that tells the user what happened, what to do and what an answer does.

**Depends on:** Task 2: the stops `round_cap`, `blocker` and `error`, and the function parks. Task 11: `cap_answered` looks in the question for a line of its own reading `Test round: <repo-relative path of the round's merged index>`.

**Where this task stops.** A refused or wrong commit, a held push and any other failed call keep the texts of `host/call_failures.py` → `function_failure_park`. Task 13 writes the questions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/test_round_templates/` — `round_cap_park.md`, `not_started_park.md`, `blocker_park.md`, `error_park.md` (new)
- `devscene-flow-host/tests/test_test_round_parks.py` (new)

**Work:**

- [ ] `round_cap_park(failed, index)`: how many rounds failed, the list of the last one, and the `Test round:` line. Any answer has that list fixed and the tests that are still open run once more; a further failed round asks again. To end the tests instead, the user marks `E` as `[-]` in the ledger, commits it, and then answers.
- [ ] `not_started_park(cause, log)`: the dev server did not start or did not answer, with the cause, the end of its log and the configured command. An answer starts it again.
- [ ] `blocker_park(test, blocker)` and `error_park(test, attempts)`: the tester said that the run cannot proceed, or none of its three returns could be read. An answer runs that test again. Each says that the results collected so far are kept and that no server is running meanwhile.
- [ ] Texts an agent or a log gave are quoted as `host/gates_parks.py` quotes them, so that no quoted text can open a section or a question of its own. Every text ends in one `## Q1 — …` question. The templates are package data with their tokens filled in one pass.
- [ ] The suite: each whole text as a literal, and a quoted text that holds a code fence and a `## ` line.

**Verification:**

- `records/round_parks.py` → `read_round_pairs` finds an answered round-cap question by its `Test round:` line, and does not find that of another round.
- No text tells the user to delete or edit a file the run writes, except the ledger mark named above.

**Deviations from plan:**

- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` is changed too, though it is no target: its two private quoting helpers are now the public `quote_block` and `without_marker`, so that this module quotes with them and not with a copy. Their behaviour is the same.
- **Assumption:** `not_started_park` names the configured command by its key, `commands.devServer` in `devscene.config.json`, not by its value, since the planned signature has no command. Reversible: one sentence of `not_started_park.md`.
- **Assumption:** `error_park` takes `attempts` as one text per attempt, the log lines `NodeSessions.exhausted_attempts` returns. Reversible: one parameter that only Task 13 uses.
- The quoted texts are not cleaned of machine paths here. Task 13 passes the blocker, the log and the attempts through its cleaner first, as `TestRoundFunctions` does with a cause.
