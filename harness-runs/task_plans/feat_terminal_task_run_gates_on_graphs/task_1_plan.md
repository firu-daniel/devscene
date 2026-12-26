### Task 1 — Let a gate round outlast the call that started it

**Goal:** `run_gate_round` can start a round of a run typed in a terminal without the launcher, stop waiting while the round runs on, and collect that same round in a later call, without starting it twice.

**Where this task stops.** It adds the options and their behaviour in one module. Task 2 decides when a finished verdict stands over uncommitted files. Task 7 passes the options, stores what a later call needs and catches the exception.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`
- `devscene-flow-host/tests/test_gate_round.py`

**Work:**

- [ ] Add a frozen `TerminalRound(call_ends: Callable[[], bool], resumed: bool = False, relaunched: bool = False)` and an optional keyword `terminal: TerminalRound | None = None` on `run_gate_round`. With `None`, every line, argument vector and answer stays as it is today.
- [ ] With `terminal` set, a start never calls `launch-sandboxed-gates.sh`. It goes straight to the start `_start_suite` makes: a `pending` lane is joined, otherwise the run copy's `run-test-suite.sh <label>` runs as the leader of a new session, under the same environment rule and the same refusals. It narrates `G: the run is typed in a terminal; {label} runs unsandboxed` in place of `UNSANDBOXED_LINE`, which names the main checkout's profile.
- [ ] With `resumed`, nothing is started and neither `GATES_HEARTBEAT` nor the start line is said again: the call goes to the poll loop. There a `pass` or `fail` in the lane is the result, whatever the tree looks like. A `no_run` starts the round once more, unless `relaunched` is already true, which is today's `GateRoundError`.
- [ ] In the poll loop, after STOP, the kill switch and PAUSE were checked and the lane read as `pending`, a true `call_ends()` raises the new `GateRoundRunning`, carrying `label`, `gate_round` and whether this round was relaunched. Each call polls at least once, so a round that is already finished is collected even in a call that is out of time.
- [ ] `_end_round` for a typed run looks for both forms of a round, the worker's `bash <suite_path> <label>` and the supervisor's form, since a session may have joined a round a headless run started. Exactly one form found is ended as today; both found is a cause and signals nothing. Update the module docstring: the bound on running the run copy's script, the new wait, and what ends a round.

**Verification:**

- `test_gate_round.py`, with a planted suite and an injected clock and process table: a typed start calls no launcher; a joined round; a call that ends while the round runs, then a resumed one that takes the verdict and starts nothing; a round that finished between the two calls; a `no_run` on resume, once started again and once refused; STOP, the kill switch and PAUSE in a resumed call, each ending the worker's group; a supervisor's round ended from a typed run; both forms found.
- Every existing case of the file passes unchanged.
- No case asserts a duration.
