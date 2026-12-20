### Task 10 — Drive the start of a round, then hand off at fix planning

**Goal:** Make one drive of the `user_review` engine start a round, or check it again on a relaunch, and hand the engine session off at the ledger's first open entry.

**Depends on:**

- Task 7: `holds_active_round(repo_root, state_dir, branch) -> bool` in `host/ledger_creation.py`, true only when the ledger on disk is the active round's own.
- Task 9: the `user_review` engine, with an empty phase table and one setup row; `SetupRequest.restart`; `REENTRY_COMMANDS` by engine in `host/run_exits.py` and the `reentry_command` argument of `act_on_exit`.

**Constraints.** A task run starts and runs as it does today. The end-of-run checks stay out of a user-review round.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py`
- `devscene-flow-host/tests/test_engine_run.py`, `test_observations.py` and `test_run_driver_command.py` beside it

**Work:**

- [ ] `engine_run.py`, the graph-change gate: for `user_review`, run it before the setup row only when `holds_active_round`. Otherwise the ledger belongs to a task run or an older round, so skip the gate, pass `restart=True` to the setup row, and let the gate run after it, where it meets the hash the new ledger just recorded. A graph change within a round still parks before anything is dispatched.
- [ ] `engine_run.py`, an engine with no phase rows: the kill switch and STOP actions before the rows use the first setup row's graph and narrator, with the engine's `reentry_command`. After the setup row, the existing hand-off returns the first open entry, `R1` on a new round, or `done` when none is open.
- [ ] `engine_run.py` → `_held`: on a `user_review` park, hold every answered top-level pair the drive did not consume, except one raised by the screen, the graph gate or a setup node. The engine session has not run, so it has not read those answers, and the watcher would otherwise archive them.
- [ ] `run_driver.py`: run the end-of-run step only for the `task` engine, and build `ObservationsTarget` with the engine's closing label. `observations.py`: `ObservationsTarget` gains `closing_label: str = CLOSING_LABEL`. With an empty label, as the `user_review` engine passes, no label line is written and one already in the file is left where it is.
- **Deviations from plan:** `host/phases.py`, not among the targets, had one docstring sentence corrected: it said a setup row runs after the graph-change gate whenever a ledger exists, which a new round over an older ledger makes false.
- [ ] Tests over `run_engine` and the command. A task ledger, then an older round's ledger, each with another graph hash: neither parks on the graph question, and each hands off at `R1`. A changed hash within the round parks. A relaunch at `R3` hands off at `R3` with the ledger's entries and recorded settings unchanged. A finished round hands off `done` with an end-of-run check configured and not run. A parked drive holds an unread Phase A answer and not a setup one. The label is kept for a task run and absent for a round.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py` passes for each of the three test files above, with the task engine's existing cases unedited.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.
