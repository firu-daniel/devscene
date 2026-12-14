### Task 9 — Create the observations file at the start of a drive and commit it at the end

**Goal:** Make every drive create the branch's observations file before its first agent starts, and commit it whichever way the drive ends.

**Depends on:** Task 8, `host/observations.py`:

- `ObservationsTarget(repo_root, main_repo, state_dir, branch, wrapper, record, home, now, log)`;
- `Observations.bind(target)`, no I/O; `start()`, which creates the file and takes back what a killed drive left; `async finish()`, which commits and never raises;
- on an unbound object, `start()` and `finish()` do nothing;
- `flush(…)`, the old call, which this task removes.

**Where this task stops.** The session table entry stays where `commands/run_driver.py` adds it now, before `finish()`; Task 11 moves it. The kill of a real process is Task 21's case.

### Targets

- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/tests/test_run_driver_command.py`
- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/tests/test_observations.py`

**Work:**

- [ ] **The bind.** `run_driver._drive` binds the target before `run_engine`. The record is `observations.json` in `host/node_sessions.py` → `planning_directory(log)`, the directory beside the run log that already holds the node streams; its name is a `Final` in `observations.py`.
- [ ] **The start.** `run_engine` calls `request.observations.start()` right after its branch check, so before the graph-change gate, the setup row and every agent. A worktree on another branch still writes nothing. A kill switch or a STOP found before that check is still recorded, because `finish()` writes a held entry.
- [ ] **The end.** `finish()` replaces `flush` in the same `finally`, so a hand-off, a park, a pause, a time stop, a STOP and a fault all commit. Remove `flush`, and its use in `test_observations.py` if Task 8 left one.
- [ ] **The docstrings.** `run_driver.py` and `engine_run.py` state the order: bind, the branch check, start, the rows, finish. Their *"Deliberately not covered"* lines no longer name an observation flush.
- [ ] **The cases.** In `test_engine_run.py`: with a bound object, the file exists when the first row's runner is called, and a branch mismatch leaves none. In `test_run_driver_command.py`: a hand-off, a kill switch and a fault each call the wrapper for `observations` once. The fault case that expected no wrapper call changes for this reason.

**Verification:**

- The three edited test files pass.
- `git grep -n "\.flush(" -- devscene-flow-host/src/devscene_flow_host/commands devscene-flow-host/src/devscene_flow_host/host/observations.py` prints nothing.
