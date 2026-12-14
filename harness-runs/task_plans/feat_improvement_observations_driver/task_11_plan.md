### Task 11 — Keep the session table live in the file, and name sessions a killed drive left running

**Goal:** Put each agent session in the file's session table when it starts and when it ends, so a killed drive keeps its table and the next drive knows which sessions were cut off.

**Depends on:**

- Task 8: `Observations.put(key, …)`, and the JSON record `{"text": …}` that `start()` reads back.
- Task 9: the drive's `bind`, `start` and `finish`.
- Task 10: `Observations` tallies and `NodeSessions`' new headings.

**What goes away.** `commands/run_driver.py` adds the table today from rows returned through `EngineOutcome`, `SetupOutcome` and `StatisticsOutcome`. Those rows are lost when a drive raises, and the Run gates row never returned its own. With the table live, the plumbing has no reader.

**Where this task stops.** Turning cut-off sessions into an entry is Task 12's: this task only exposes them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`, `host/setup_run.py`, `host/statistics_run.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_observations.py`, `test_node_sessions.py`, `test_engine_run.py`, `test_statistics_run.py`, `test_run_driver_control.py`

**Work:**

- [ ] **The table.** One `flow-efficiency` entry per drive, `Agent sessions of this drive`, put under one key. Its evidence is `seq node agent attempt result duration cost: ` and the rows joined by `; `, its cost `<n> agent session(s)`. `Observations.session_started(seq, node, agent)` adds the row `<seq> <node> <agent> running`. `Observations.session_ended(seq, row)` replaces that session's row, or appends one for a session with no seq.
- [ ] **The calls.** `NodeSessions.open` calls `session_started`, and the place that appends to `rows` calls `session_ended` with the same row text. `NodeSessions.rows` stays.
- [ ] **The record.** It also keeps `running`, the list of `<node> (<agent>)` started and not ended. `start()` keeps the list it found as `interrupted()`, a tuple that is `()` for a first drive, after a landed commit, or for a record without the key. A fresh drive's own sessions never appear there.
- [ ] **The plumbing.** Remove `session_rows` from `EngineOutcome`, `_RowResult`, `SetupOutcome` and `StatisticsOutcome`, and the table code and its constants from `run_driver.py`. Their docstrings follow.
- [ ] **The tests.** A row is on disk as `running` while its session is open and replaced when it ends; a record left with a running session gives `interrupted()` to the next object, and one whose sessions all ended gives `()`. Assertions on `session_rows` become assertions on the sessions or the file.

**Verification:**

- The edited test files pass.
- `git grep -n "session_rows" -- devscene-flow-host` prints nothing.

**Deviations from plan:**

- **Assumption:** a timed-out session's row shows `-` for its seq, but `NodeSessions` ends it under the seq it was opened with, so its `running` row is replaced and it is not reported as interrupted. Reversible: one argument of one call.
- **Assumption:** the record leaves `running` out when no session is running, which reads back as `()`. Reversible: one condition in `_save_record`.
