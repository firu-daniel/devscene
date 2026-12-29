### Task 6 — Start the dev server and wait for its answer

**Goal:** The flow host starts the configured dev server for the checkout the run is in, on a free port, and knows that the server that answers is its own. The server outlives the call.

**Depends on:** Task 5: `DevServerRecord` and `DevServerStore`, `read_processes`, `own_processes(record, table)`, and `stop_dev_server`, which never raises and answers a line only when something is left.

**Where this task stops.** Task 11 calls `ensure_dev_server` before each test and turns its answer into a graph outcome.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/dev_server.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/tests/test_dev_server.py` (new)
- `devscene-flow-host/tests/test_config.py`

**Work:**

- [ ] `HarnessConfig` gains `dev_server_command`, from `commands.devServer`, or `None`, and `qa_port_seed`, from `qa.portSeed`, `3001` when absent. Match how the reader treats its other keys.
- [ ] The start. The port comes from `bash <plugin dir>/scripts/find-free-port.sh <seed>`. The command is `commands.devServer` with the port appended, run by `bash -c` from the checkout's root, as the leader of a new session, with its output in a log file under the state directory's `scratch/` and no pipe held open. The child waits for one line on its standard input before it runs the command. The host first records its id and start time, then sends the line, so a call killed in between starts no server. Every other script comes from the main checkout or the plugin; this command alone is the run copy's, because it serves the code under test. The docstring says so.
- [ ] `async ensure_dev_server(..., halted, call_ends)`:
  - A recorded server that has answered, is alive and answers now is `Ready(base_url, checked=True)`, with nothing started. `base_url` is `http://localhost:<port>`.
  - A recorded one that died is started again on the same port when that port is free.
  - While waiting, it asks `bash <plugin dir>/scripts/poll-dev-server.sh <port> 1` again and again, and reads the processes into the record each time. The wait is 60 seconds after the command has exited with `0`, and 600 seconds while the command itself still runs, since the shipped wrapper may build first.
  - A command that fails, a server that dies, or an answer from a port whose listener is not the run's stops the attempt and starts another, three attempts at most. The listener is read with `lsof`; when `lsof` cannot be read, an own process alive is enough.
  - When the process table cannot be read, an answer counts, and the result is `Ready(..., checked=False)`.
- [ ] Its other answers: `NotStarted(cause)`, with the last attempt's cause and the last lines of its log, also when `commands.devServer` is absent; and `Halted()` when `halted()` is true, which is STOP, the kill switch or PAUSE. After both nothing of the run's is left running. When `call_ends()` is true during a wait it raises `DevServerStarting`, whose message is one line, and the next call goes on with the same wait.
- [ ] The suite, with small real servers as scripts under `tmp_path`: a wrapper that leaves a server behind and exits; a command that stays in the foreground; a failing command; a server that never answers; one that dies; a port taken between the probe and the start; an unreadable process table; a halt and an ended call during the wait. The waits are shortened through test-only environment variables capped at their real values, as `PD_GATE_POLL_SECS` is.

**Verification:**

- The caller's process can exit while the server goes on answering, and a second process then gets `Ready` with the same URL and starts nothing.
- After every `NotStarted` and `Halted`, no process of the run's is alive.

**Deviations from plan:**

- The `bash` that leads the session stays as a `sleep` after the command has ended, until the server is stopped. A wrapper can start its server and exit between two readings of the process table; `own_processes` could then no longer tell that server as the run's, and it would be left behind.
- The command's exit status goes to a file beside the log, `dev_server-<branch>-<attempt>.exit`, and the attempt's number is in the log's name. A later call has no other way to know when the command ended, with what status, and how many attempts were made; `DevServerRecord` is unchanged.
- Without a readable process table, an attempt that leaves something behind is the last one: a further start would replace the only record of it. `NotStarted` then names the process ids, and the next call starts again once they are gone. So "nothing of the run's is alive" does not hold in that case.
- `lsof` exits alike for a failure and for no listener. On a port that answers, no listener named therefore counts as "`lsof` cannot be read".
- After an answer that was not the run's, the next attempt looks for a port from the next number up.
- **Assumption:** `NotStarted` carries the end of the log in a field of its own, `log`, beside `cause`, since Task 12 takes the two apart; it has no caller yet, so its shape is reversible.
- **Assumption:** `ensure_dev_server` takes a `DevServerRequest` with the worktree, state directory, branch, plugin directory and environment, and reads the command and the port seed from the run copy's configuration; it has no caller yet, so its shape is reversible.
- **Assumption:** an unusable `qa.portSeed` reads as `3001`, as an unusable `docs.root` reads as unset, and a `commands.devServer` that is not a string is a `RecordError`, as `commands.typecheck` is; one function each, so it is reversible.
- **Evidence downgrade:** the suite ran without `ps`, which this session's sandbox refuses. Its process table came from `lsof`, with the time a process was first seen as its start time. The start, the wait and the stop over the real `ps` table were therefore not run here; the same cases use `ps` wherever it runs.
