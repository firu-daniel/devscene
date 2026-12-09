### 2. Have `test_pause_with_no_round_in_flight_is_narrated` pass an empty process-table stand-in

**Site:** `devscene-flow-host/tests/test_gate_round.py` → `test_pause_with_no_round_in_flight_is_narrated`, which asserts `"G: PAUSE during task_round_1: no round in flight to end"`.

**Failing test:** `devscene-flow-host/tests/test_gate_round.py` → `test_pause_with_no_round_in_flight_is_narrated`. The log does not name it: it is one of the three failures counted in `4 failed, 1683 passed` that the log does not print. It is inferred from the tree, because it reaches the real `ps` on PAUSE and asserts the line that follows.

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_pause_with_no_round_in_flight_is_narrated` under the gate sandbox, then `_end_round_on_pause` narrates `G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'`, where the test expects `G: PAUSE during task_round_1: no round in flight to end` (gate 13j: `FAIL  13j devscene-flow-host tests (exit 1, 100 s)`).

**The failure, quoted from the log** (the sibling failure the log prints, with the same expected line and the same refused spawn):

```
        E         At index 2 diff: "G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'" != 'G: PAUSE during task_round_1: no round in flight to end'
        ================== 4 failed, 1683 passed in 99.54s (0:01:39) ===================
```

**Diagnosis.** This failure is *new this round* (there is no earlier log). It has the same cause as Finding 1: the gate sandbox refuses the `ps` exec, so the code never reaches the empty-table branch that narrates `PAUSE_NO_ROUND_LINE`.

**Suspected shared cause:** likely the same cause as Finding 1. The refused exec of setuid `/bin/ps` comes before the table parse.

**Authorised by:** harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md — "Q1: (c). Authorised: give the round-ending code an injectable process-table reader (defaulting to the real `ps` read), and have the PAUSE tests in `devscene-flow-host/tests/test_gate_round.py` pass a stand-in, so no test depends on the host's real `ps`. Do not lift the sandbox for any gate and do not add a `sandbox.optOut` entry."

**Fix.** This finding needs Finding 1's seam (`run_gate_round`'s `read_process_table` keyword and `_run`'s pass-through).

- [ ] Pass a stand-in reader that returns `exit=0` with an empty table, or with lines that match no supervisor's args. Keep the assertion `lines == [_HEARTBEAT, "G: PAUSE during task_round_1: no round in flight to end"]` unchanged.

The only test file this finding edits is `devscene-flow-host/tests/test_gate_round.py`.
