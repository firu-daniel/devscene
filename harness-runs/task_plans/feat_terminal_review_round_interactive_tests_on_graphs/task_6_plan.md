### Task 6 — Word a round's questions and heartbeat

**Goal:** Each question the interactive tests stop with names the user-review round it belongs to, and a tester of a round has the heartbeat the user-review instructions give it.

**Depends on:** Task 3: `QaScope` with `entry`, `title_prefix`, `park_line` (`Interactive tests: user-review round <n>`, or `None` for a task run) and `heartbeat_tag` (`E` or `QA`); `TASK_QA`; `round_qa(number)`.

**Where this task stops.** Task 7 passes the scope in and writes the questions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_parks.py`
- `devscene-flow-host/src/devscene_flow_host/host/test_round_templates/round_cap_park.md`
- `devscene-flow-host/src/devscene_flow_host/host/test_dispatch.py`
- `devscene-flow-host/tests/test_test_round_parks.py`
- `devscene-flow-host/tests/test_test_dispatch.py`

**Work:**

- [ ] The four builders take `scope: QaScope = TASK_QA`. A title opens with `scope.title_prefix`. `round_cap_park.md` names the ledger entry through a token `<entry>` in place of its three `E`s: marking `R4` as `[-]` and committing that is a round's way to end the tests.
- [ ] `scoped_body(scope, body) -> str`: the body as given without a `park_line`, else that line, a blank line and the body. The four builders use it. Task 7 also uses it for the question of a failed commit or push, whose text `host/call_failures.py` gives. The line stands on its own, which is how `QaScope.answered_pairs` finds the round's questions.
- [ ] `test_dispatch.py`: `tester_heartbeat(test, scope=TASK_QA)` is `[<tag> · qa · test <T> · iter 0] → qa-tester`. The prompt itself does not change: it names the folder of the round the results record holds.
- [ ] The cases: one question of a round, asserted whole, with its line, its title and `R4`; a text of an agent's that holds the line of another round, quoted, so that it is no line of its own; the round's heartbeat.

**Verification:**

- Every existing case of the two suites passes unchanged, so a task run's questions keep their text byte for byte.
- A template that was not meant to change has no diff: only `round_cap_park.md` has one.

**Deviations from plan:** The plan speaks of three `E`s in `round_cap_park.md`; the file names the ledger entry twice. Both are now `<entry>`.
