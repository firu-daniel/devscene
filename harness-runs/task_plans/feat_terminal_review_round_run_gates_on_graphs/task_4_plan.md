### Task 4 — Run the round's Run gates row in a typed round

**Goal:** `run_review_gates_row` takes a `RowRequest` with a `terminal`: the session starts the agents, a gate round may outlast the call, and the user's files stay the user's. Without a `terminal` it does what it does today.

**Depends on:**

- Task 1: `round_gates(number)`, the round's `GateScope`.
- Task 2: `TerminalGates`, `prepare_gates` and `GuardedGatesFunctions` take that scope.
- Task 3: `act_on_review_gates_exit(…, typed=True)` and `park_users_files`.

**The model to follow** is `host/run_gates_run.py` → `run_gates_row`, whose docstring lists under *"With `RunGatesRequest.terminal` set"* how the task run's row differs. Share its pieces, do not copy them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/review_gates_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py`, only where a piece both rows need moves out of it
- `devscene-flow-host/tests/test_terminal_review_gates_row.py` (new)

**Work:**

- [ ] Signature: add `round_number: int | None = None` and `call_ends: Callable[[], bool] = never_ends`. With a `terminal` the number is required, a `ValueError` without it, and the row, its gate key, its round line and its pairs are that round's. Without one the active round is taken, as now.
- [ ] Entry. A call that `resumes` the flow continues the saved `Dispatch` or `Call`: it asks nothing, publishes nothing and prepares nothing. Any other saved step there is a `ValueError`. A fresh call keeps today's order: an open question of the round, an answered function interrupt, a saved `Call`, else `resolve`. It differs in this:
  - `publish_landed` alone stands where `start_round_fixes` does, whose restore would remove the user's files.
  - An answered interrupt at `limit` or `advance` starts at `resolve`, so the fix is made again whole.
  - Before a walk that starts at `resolve`, `prepare_gates` runs and the gate round is resolved again. A refusal is `park_users_files`: no walk moved and no answer is used.
- [ ] Composition: `TerminalSessions`, `TerminalExecutor` with the screened prompts, `terminal.wrap`, the drive's limits, signals and counter, and `GuardedGatesFunctions`. `GatesMemory`, `ReviewAnswers`, the `GatesPromptBuilder` and the `GateFixLoop` are restored in a call that resumes. `RunGatesFunctions` gets `leave_out` and `terminal_round`. Build the stack before the walk moves.
- [ ] Ends: `AgentsNeeded` after `hold`, `GateRoundRunning` as `WaitNeeded` after `hold_wait`, every other end after `end`, an exception included. Each gives the used pairs to `note_consumed`. They are today's: the pairs no agent reads, the plan's once its commit landed, and `FixItemAnswers.consumed` of the node the walk waits at. A limit question's answer is used once its fix landed.
- [ ] The docstring gets the list of these differences.

**Verification:**

- `test_terminal_review_gates_row.py`, over the real graph:
  - A pass at once. A fail, then the plan's writer, its reviewer, each layer's implementer and reviewer, one agent per call, then a pass in round 2.
  - A round over three calls, started once. No launcher is called.
  - A failed review whose next call hands the implementer that review's file. Five failed reviews over several calls ask the limit question, and its answer reaches that fix alone.
  - Each function's failure asked, answered and gone on from. An answer of the task run's gates or of round 1 is in no prompt of round 2 and is not consumed.
- The same row with a review file of round 2 on disk and `round_number=1` works on round 1's lane, plans and pairs.
- `test_review_gates_run.py` and `test_run_gates_run.py` need no edit.

**Deviations from plan:**

- The plan continues any saved `Call` in a fresh call. A saved `Call` at `resolve` is a start there instead, so `prepare_gates` runs: `host/gate_units.py` keeps the recorded unit open at `resolve` for a call killed right after it started the walk again, and continuing would leave the writer's half-written plan in place. `test_an_interrupted_writer_is_put_back_before_the_walk_starts_again` holds it.
- `host/loop_run.py` is not a target. Its `_RERUN_WHOLE_NODES` became `RERUN_WHOLE_NODES`, so that this row imports the `limit` and `advance` set rather than copying it.
- The pieces both rows share stay in `host/run_gates_run.py` as public functions, as `round_cap_exit_park` and `gates_exit_park` already do, rather than in a new module.
- **Assumption:** `round_number` and `call_ends` given without a `terminal` are ignored, not refused — reversible, since no caller passes them yet.
- `test_review_gates_run.py` and `test_run_gates_run.py` have no edit, and this unit did not run them: deferred to the Run gates phase.
