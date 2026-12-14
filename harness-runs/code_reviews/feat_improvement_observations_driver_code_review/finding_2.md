### 2. `NodeSessions.rows` has no reader left outside the tests

**Site:** `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` → `NodeSessions.rows` (`def rows(self) -> tuple[str, ...]:`), `self._rows: list[str] = []` in `__init__`, and `self._rows.append(row)` in `_record_launch`.

**Problem.** Before this branch the engine passed each row's `sessions.rows` up to `commands/run_driver.py`, which built the session-table observation from them. The branch moved that table into `Observations.session_started` / `session_ended` and removed every `session_rows` field. Nothing under `devscene-flow-host/src/` reads `rows` any more, so `_rows` is a second copy of the table kept only for tests, which then assert on that copy rather than on what reaches the observations file.

Behaviour is correct today, so this is a Nice to Have. Confirmed by searching `devscene-flow-host/src` and `devscene-flow-host/tests` for `.rows`.

**Fix.**

1. In `node_sessions.py`, delete the `rows` property, the `self._rows` attribute and the `self._rows.append(row)` line. `_record_launch` keeps building `row` and passing it to `session_ended`.
2. In the module docstring, change "It then appends one row" to "It then builds one row", and "each appended row goes to" to "each row goes to".
3. In `devscene-flow-host/tests/test_node_sessions.py`, assert on the recording stand-in, taking `observations` from `_sessions(…)` where the case drops it today:
   - in `test_two_sessions_write_their_streams_the_run_stream_and_the_manifest`, `test_a_timeout_launch_without_usage_gives_its_row_and_no_exception`, `test_a_mismatched_result_is_not_paired`, `test_a_completed_usage_pairs_with_the_infra_failure_the_planning_executor_made` and `test_a_missing_cost_is_a_dash`, replace `sessions.rows == (…)` with `[row for _, row in observations.ended] == […]`, the row literals unchanged;
   - in `test_an_opened_session_is_reported_started_and_ended_with_its_row`, delete `assert sessions.rows == (row,)`, which the `observations.ended` assertion above it already covers;
   - in `test_a_call_run_keeps_its_result_and_writes_no_line`, replace `assert sessions.rows == ()` with `assert observations.ended == []`.
4. Delete `assert len(outcome.sessions.rows) == 3` in `devscene-flow-host/tests/test_planning_run.py` and `assert len(outcome.sessions.rows) == 1` in `devscene-flow-host/tests/test_loop_run.py`. Each case already asserts the exact agents launched. Keep the `outcome.sessions is not None` lines.

Run each edited test file with `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
