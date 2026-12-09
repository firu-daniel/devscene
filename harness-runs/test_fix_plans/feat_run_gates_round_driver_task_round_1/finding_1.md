### 1. Give `_end_round_on_pause` an injectable process-table reader, and have the process-group PAUSE test pass a stand-in

**Site:** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round_on_pause`, the call `answer = await _run(PROCESS_TABLE_ARGV, request)`; and `run_gate_round`, whose keyword `clock: Callable[[], float] = time.time` is the existing injection seam (around line 136, a hint only). Test site: `devscene-flow-host/tests/test_gate_round.py` → `_run` (the helper building `GateRoundRequest` and calling `asyncio.run(run_gate_round(request, clock=clock))`) and `test_pause_ends_the_rounds_process_group_and_interrupts`.

**Failing test:** `devscene-flow-host/tests/test_gate_round.py` → `test_pause_ends_the_rounds_process_group_and_interrupts`. The log does not name it: it is one of the three failures counted in `4 failed, 1683 passed` that the log does not print. It is inferred from the tree, because it reaches the real `ps` on PAUSE and asserts the line that follows.

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_pause_ends_the_rounds_process_group_and_interrupts` under the gate sandbox, then `_end_round_on_pause` cannot spawn `ps` and narrates `G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'`, where the test expects `G: PAUSE during task_round_1: ended the round's process group` (gate 13j: `FAIL  13j devscene-flow-host tests (exit 1, 100 s)`).

**The failure, quoted from the log** (the sibling failure the log prints, same refused spawn):

```
  FAIL  13j devscene-flow-host tests (exit 1, 100 s)
        E         At index 2 diff: "G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'" != 'G: PAUSE during task_round_1: no round in flight to end'
        ================== 4 failed, 1683 passed in 99.54s (0:01:39) ===================
```

**Diagnosis.** This failure is *new this round* (there is no earlier log). `_end_round_on_pause` always reads the process table by executing `PROCESS_TABLE_ARGV` (`("ps", "-A", "-ww", "-o", "pid=,pgid=,args=")`) through `_run` → `asyncio.create_subprocess_exec`. On this host `/bin/ps` is setuid-root, and the gate sandbox refuses to execute it. The spawn raises `OSError`, and the `except OSError` branch narrates `PAUSE_NOT_ENDED_LINE`, as designed. The test cannot get the process-table answer it was written for, because the code under test has no way to take a process table other than the host's. The supervisor stand-in that `fake_launcher.start_supervisor` starts is real, and `os.killpg` against it is not what was refused. Only the `ps` exec was refused.

**Authorised by:** harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md — "Q1: (c). Authorised: give the round-ending code an injectable process-table reader (defaulting to the real `ps` read), and have the PAUSE tests in `devscene-flow-host/tests/test_gate_round.py` pass a stand-in, so no test depends on the host's real `ps`. Do not lift the sandbox for any gate and do not add a `sandbox.optOut` entry."

**Fix.**

- [ ] In `gate_round.py`, add a public process-table seam next to `PROCESS_TABLE_ARGV`. One shape is a frozen dataclass `ProcessTable` carrying `exit: int | None` and `stdout: str`, a type alias `ProcessTableReader = Callable[[GateRoundRequest], Awaitable[ProcessTable]]`, and a default `async def read_process_table(request: GateRoundRequest) -> ProcessTable` that runs `_run(PROCESS_TABLE_ARGV, request)` and returns its `exit` and `stdout`. An `OSError` from the spawn still propagates out of the default reader unchanged.
- [ ] Give `run_gate_round` a keyword `read_process_table: ProcessTableReader = read_process_table` beside `clock`, and pass it to `_end_round_on_pause`. That function calls it in place of `_run(PROCESS_TABLE_ARGV, request)`. Keep everything after the call byte-identical: the `except OSError` → `not_ended(error)`, the `ps exited {exit}` cause, the `_PROCESS_LINE` parse, the leader and follower logic, `killpg` and every narrated line. A real run passes nothing and keeps the real `ps` read.
- [ ] Update the module docstring's `_end_round_on_pause` paragraph to say the process table is read through the injectable reader, which defaults to `PROCESS_TABLE_ARGV`. The layer requires a docstring that states the rule.
- [ ] In `test_gate_round.py`, give `_run` a keyword for the reader and pass it through to `run_gate_round`. In `test_pause_ends_the_rounds_process_group_and_interrupts`, pass a stand-in async reader that returns `exit=0` and a one-line table `f"{pid} {pid} bash {os.path.abspath(fake_launcher.launcher_of(main).parent)}/launch-sandboxed-gates.sh --supervise {worktree.resolve()} task_round_1"`, using the real `pid` that `start_supervisor` returned. That way the real `killpg` still ends the real stand-in group. Write the expected args from the launch form's rule, never from the code under test's output. Keep the assertions as they are.
- [ ] Do not add any test that runs the default reader, because that would depend on the host's real `ps`.

The only test file this finding edits is `devscene-flow-host/tests/test_gate_round.py`.
