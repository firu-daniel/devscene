### 3. Have `test_a_supervisor_leading_no_group_is_not_ended` pass a stand-in table whose supervisor leads no group

**Site:** `devscene-flow-host/tests/test_gate_round.py` → `test_a_supervisor_leading_no_group_is_not_ended`, which starts `stand_in = subprocess.Popen([... "--supervise", ...])` and asserts `"the supervisor of task_round_1 does not lead its own process group"`.

**Failing test:** `devscene-flow-host/tests/test_gate_round.py` → `test_a_supervisor_leading_no_group_is_not_ended`. The log does not name it: it is one of the three failures counted in `4 failed, 1683 passed` that the log does not print. It is inferred from the tree, because it reaches the real `ps` on PAUSE and asserts the line that follows.

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_a_supervisor_leading_no_group_is_not_ended` under the gate sandbox, then `_end_round_on_pause` narrates `G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'`, where the test expects `... the round was not ended: the supervisor of task_round_1 does not lead its own process group` (gate 13j: `FAIL  13j devscene-flow-host tests (exit 1, 100 s)`).

**The failure, quoted from the log** (the sibling failure the log prints, with the same refused spawn):

```
        E         At index 2 diff: "G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'" != 'G: PAUSE during task_round_1: no round in flight to end'
        ================== 4 failed, 1683 passed in 99.54s (0:01:39) ===================
```

**Diagnosis.** This failure is *new this round* (there is no earlier log). It has the same cause as Finding 1: the `ps` exec is refused before the code sees the follower-only table.

**Suspected shared cause:** likely the same cause as Finding 1. The refused exec of setuid `/bin/ps` comes before the table parse.

**Authorised by:** harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md — "Q1: (c). Authorised: give the round-ending code an injectable process-table reader (defaulting to the real `ps` read), and have the PAUSE tests in `devscene-flow-host/tests/test_gate_round.py` pass a stand-in, so no test depends on the host's real `ps`. Do not lift the sandbox for any gate and do not add a `sandbox.optOut` entry."

**Fix.** This finding needs Finding 1's seam.

- [ ] Pass a stand-in reader that returns `exit=0` and one line whose pid differs from its pgid, with the supervisor's exact args: `bash <abspath of the launcher's directory>/launch-sandboxed-gates.sh --supervise <worktree.resolve()> task_round_1`. The pid may be `stand_in.pid` and the pgid `os.getpgid(stand_in.pid)`. The stand-in process may also be dropped, with fixed literal numbers that differ used instead. The code returns before any `killpg` on this branch. Keep the expected line unchanged. Keep `stand_in.poll() is None` only if the real stand-in process is kept.

The only test file this finding edits is `devscene-flow-host/tests/test_gate_round.py`.
