### Task 3 — Say whose interactive tests are meant

**Goal:** One value, `QaScope`, holds everything in which the interactive tests of a user-review round differ from a task run's, so that the existing loop serves both. The testers' results of a round are kept apart from every other round's.

**Depends on:** Task 2: `read_review_test_round(repo_root, state_dir, branch, review_round) -> TestRound`, beside `read_test_round(repo_root, state_dir, branch)`.

**Where this task stops.** No caller uses the scope yet: Tasks 4 to 7 do. The model to follow is `host/gate_units.py` → `GateScope`, `TASK_GATES`, `round_gates`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/qa_scope.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/interactive_tests_flow.py`
- `devscene-flow-host/src/devscene_flow_host/host/test_results.py`
- `devscene-flow-host/src/devscene_flow_host/records/round_parks.py`
- `devscene-flow-host/tests/test_qa_scope.py` (new)
- `devscene-flow-host/tests/test_test_results.py`

**Work:**

- [ ] `interactive_tests_flow.py`: `REVIEW_INTERACTIVE_TESTS_FLOW = "user_review_interactive_tests"`. The module still imports nothing from the package. `round_parks.py`: `INTERACTIVE_TESTS_PARK_LINE = "Interactive tests: user-review round {number}"`.
- [ ] `qa_scope.py`: the frozen dataclass `QaScope`, with `TASK_QA` and `round_qa(number)`. Its fields, task run then round:
  - `flow`: `INTERACTIVE_TESTS_FLOW`; `REVIEW_INTERACTIVE_TESTS_FLOW`;
  - `entry`, the ledger entry, which also opens the row's narrated lines and names its pause phase: `QA_ENTRY`; `REVIEW_QA_ENTRY`;
  - `review_round`: `None`; `number`;
  - `heartbeat_tag`: `E`; `QA`;
  - `title_prefix`, of a question's title: `Phase E`; `Interactive tests of user-review round <number>`;
  - `park_line`: `None`; `INTERACTIVE_TESTS_PARK_LINE` for `number`;
  - `reentry_command`: `REENTRY_COMMANDS` of the engine.
- [ ] Its methods, each over `(repo_root, state_dir, branch)`:
  - `test_round(…) -> TestRound`, the reader for the scope;
  - `require_screened(…)`: `require_screened_prompt`, or `require_screened_fixes` with the round's number, which a review file of a later round does not disturb;
  - `open_nodes(graph, …) -> tuple[str, ...]` and `answered_pairs(graph, …) -> list[AnsweredPair]`: today's `open_park_nodes` and `own_answered_pairs`. For a round only the questions that also have its `park_line` count (`records/round_parks.py`), so an answer never reaches another round.
- [ ] `test_results.py`: `test_results_path` and `RoundResultsStore` take `review_round: int | None = None`. With one the file is `<stateDir>/.flow_walker_state/test_results/user_review_<n>/<quoted branch>.json`. Without one the path, and in both cases the document, stay as they are. A folder number alone cannot tell a stale result of the task run from the round's own, and a blocked result has no file to go stale.
- [ ] The cases: each field of both scopes; an answered and an open question of another round, and one of the task run's graph, which a round does not see; a blocked result stored for the task run and for round 1, both of test round 1, which round 2's store does not return.

**Verification:**

- `qa_scope.py` can be imported without a cycle through `host/phases.py`, which imports `interactive_tests_flow.py`.
- The existing cases of `test_test_results.py` pass unchanged.
