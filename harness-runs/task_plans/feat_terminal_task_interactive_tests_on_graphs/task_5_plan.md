### Task 5 — Know the run's own dev server and stop only that

**Goal:** A record names the dev server a run started, precisely enough that any later call can stop it, and that no process the run did not start is ever signalled.

**Where this task stops.** Task 6 starts the server and writes this record. Tasks 13 and 16 decide when `stop_dev_server` is called.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/dev_server_record.py` (new)
- `devscene-flow-host/tests/test_dev_server_record.py` (new)

**Work:**

- [ ] `DevServerRecord`, frozen: `port`; `group`, the process group the start command leads; `members`, each known process as its id with its start time; `seen_at`, when they were last read; `log`; and `answered`, whether the server has answered. `DevServerStore` keeps it at `<stateDir>/.flow_walker_state/dev_servers/<quote(branch, safe="")>.json`, written whole under `RefusalStore`'s lock. A file that does not decode reads as `None`.
- [ ] `read_processes()`: `ps -A` with the columns `pid=`, `ppid=`, `pgid=` and `lstart=`, as one fixed argument vector with `LC_ALL=C`. It answers `None` when `ps` cannot be run or exits non-zero. It is a parameter of every function that needs it, as in `host/gate_round.py`.
- [ ] `own_processes(record, table)`. A process is the run's when one of these holds:
  - its id and its start time are a recorded member's;
  - it is in `group`, and a recorded member that is alive is in that group too;
  - it is in `group`, and it started between the first recorded start time and `seen_at`;
  - its parent, or a parent further up, is the run's by one of the rules above.

  An id that now has another start time belongs to somebody else. The caller's own process and group are never the run's.
- [ ] `stop_dev_server(...)`: sends `TERM` to each own process by its id, never to a port or a whole group, waits a bounded time, sends `KILL` to those left, and removes the record once none is alive. With no record it does nothing. When the table cannot be read, or a process is still alive at the end, it keeps the record and answers one line naming the port and the process ids. It never raises.
- [ ] The suite, over real child processes in groups of their own and over planted tables: a leader that exited and left a child; a child in another group; a reused id; an unrelated listener on the recorded port, which stays alive; a process that ignores `TERM`; an unreadable table.

**Verification:**

- `plugin/scripts/kill-dev-server.sh` is not called: it stops whatever listens on the port. The docstring says so.
- After `stop_dev_server` in the unrelated-listener case that listener still answers.
- No case asserts a duration.
