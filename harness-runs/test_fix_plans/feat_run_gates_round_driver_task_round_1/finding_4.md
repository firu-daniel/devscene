### 4. Thread the process-table reader through the Run gates row, and have the drive's PAUSE tests pass a stand-in

**Site:** `devscene-flow-host/src/devscene_flow_host/host/run_gates.py` → `RunGatesFunctions.__init__` (keyword-only `environ: Mapping[str, str],` `observations: Observations,`) and `_run_round` (`result = await run_gate_round(`). Also `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `class RunGatesRequest` (its last field is `environ: Mapping[str, str]`) and the `functions = RunGatesFunctions(` construction in `run_gates_row`. Test sites: `devscene-flow-host/tests/test_run_gates_drive.py` → `_drive` (`request = RunGatesRequest(`) and `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again`; `devscene-flow-host/tests/test_run_gates_run.py` → `_drive` and `test_pause_mid_wait_ends_the_round_and_writes_the_g_pause`.

**Failing test:** `devscene-flow-host/tests/test_run_gates_drive.py` → `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again`. The log reports it at `tests/test_run_gates_drive.py:308`.

**Class:** Wrong behaviour
**Failure:** If gate 13j runs `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` under the gate sandbox, then the drive narrates `"G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'"` at index 2, where the test expects `'G: PAUSE during task_round_1: no round in flight to end'`. The test fails with `AssertionError` (gate 13j: `FAIL  13j devscene-flow-host tests (exit 1, 100 s)`).

**The failure, quoted from the log:**

```
  FAIL  13j devscene-flow-host tests (exit 1, 100 s)
            def test_pause_ends_the_round_and_a_resumed_drive_launches_it_again(tmp_path: Path) -> None:
        >       assert lines == [
                    "G: round 1 runs its gates",
                    "[G · gates · round 1] → run-test-suite.sh",
                    "G: PAUSE during task_round_1: no round in flight to end",
                    "PAUSED: feat_x — G",
                ]
        E       assert ['G: round 1 ...: feat_x — G'] == ['G: round 1 ...: feat_x — G']
        E         At index 2 diff: "G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'" != 'G: PAUSE during task_round_1: no round in flight to end'
        tests/test_run_gates_drive.py:308: AssertionError
        ================== 4 failed, 1683 passed in 99.54s (0:01:39) ===================
```

**Diagnosis.** This failure is *new this round* (there is no earlier log). The drive reaches `gate_round.py` → `_end_round_on_pause` through `run_gates_row` → `RunGatesFunctions._run_round` → `run_gate_round(GateRoundRequest(...))`. That call passes no process-table reader, so even with Finding 1's seam the drive still spawns the real `ps`, which the gate sandbox refuses (`/bin/ps` is setuid-root on this host). The question file placed this test in `tests/test_gate_round.py`, but the log and the tree both put it in `tests/test_run_gates_drive.py`. The answer's stated aim, "so no test depends on the host's real `ps`", covers it. `test_run_gates_run.py` → `test_pause_mid_wait_ends_the_round_and_writes_the_g_pause` takes the same path and spawns the real `ps` too. It passes only because it asserts no PAUSE line, so it is brought under the same stand-in to meet the answer's aim.

**Suspected shared cause:** likely the same cause as Finding 1. The refused exec of setuid `/bin/ps` in `_end_round_on_pause`.

**Authorised by:** harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md — "Q1: (c). Authorised: give the round-ending code an injectable process-table reader (defaulting to the real `ps` read), and have the PAUSE tests in `devscene-flow-host/tests/test_gate_round.py` pass a stand-in, so no test depends on the host's real `ps`. Do not lift the sandbox for any gate and do not add a `sandbox.optOut` entry."

**Fix.** This finding needs Finding 1's seam (`ProcessTableReader` and `read_process_table` in `gate_round.py`).

- [ ] In `run_gates_run.py`, add a last field `read_process_table: ProcessTableReader = read_process_table` to `RunGatesRequest`, imported from `devscene_flow_host.host.gate_round`. Pass it to `RunGatesFunctions(...)` in `run_gates_row`. Because the field has a default, `engine_run.py`'s `RunGatesRequest(` construction is left as it is and keeps the real `ps` read.
- [ ] In `run_gates.py`, give `RunGatesFunctions.__init__` a keyword-only `read_process_table: ProcessTableReader = read_process_table`, store it, and pass it as `run_gate_round(GateRoundRequest(...), read_process_table=self._read_process_table)` in `_run_round`.
- [ ] Update both modules' docstrings where they describe what the request carries or how the round is run.
- [ ] In `test_run_gates_drive.py`, have `_drive` pass a stand-in async reader into `RunGatesRequest`. It returns `exit=0` with an empty table, because the fake launcher starts no supervisor. Keep every assertion of `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` unchanged, including `"G: PAUSE during task_round_1: no round in flight to end"`.
- [ ] In `test_run_gates_run.py`, have `_drive` pass the same kind of stand-in, so that `test_pause_mid_wait_ends_the_round_and_writes_the_g_pause` stops spawning the real `ps`. Keep its assertions unchanged.

The test files this finding edits are `devscene-flow-host/tests/test_run_gates_drive.py` and `devscene-flow-host/tests/test_run_gates_run.py`.

- **Deviations from plan:** The row-`G.4` before-run of `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` was not taken; the fix was implemented straight from the finding. The after-run (`bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py`: 10 passed) ran in the implementer's session, not under gate 13j's sandbox, so it shows the stand-in path passes but does not by itself reproduce the refused `ps`; that closure rests on the drive no longer reaching `gate_round.read_process_table` (`_drive` passes `_empty_process_table`), and the Run gates phase's gate 13j run verifies it.
