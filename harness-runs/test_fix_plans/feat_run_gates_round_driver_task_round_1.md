# Test Fix Plan: feat_run_gates_round_driver — task round 1

## Context

- **Branch:** `feat_run_gates_round_driver`
- **Test log:** `harness-runs/test_run_logs/feat_run_gates_round_driver/task_round_1.log`
- **Earlier logs:** none — this is round 1, so every failure is classed *new this round*.
- **Summary:** The typecheck gate passed (`exited 0`). In the test gate, sub-gate `13j devscene-flow-host tests` failed with `4 failed, 1683 passed`. The one failure the log prints shows the sandboxed gate run refusing to execute the host's `ps`, so the plan has no fixable entry and puts the failure under `## Not fixable on this branch`.

The log's two `SKIPPED` lines (`13d Python container tests`, `14d zizmor over the rendered workflows`) and its `== gates this script cannot run` list are neither failures nor passes. They yield no entry.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. `[ ]` markers anywhere else, including inside per-finding files, are informational only.

None — this round has no failure that can be fixed on the branch.

## Must Fix

None.

## Not fixable on this branch

### 13j devscene-flow-host tests — the gate's sandbox refuses to execute `ps`

**Quoted failure (the only one the log prints):**

```
  FAIL  13j devscene-flow-host tests (exit 1, 100 s)
            def test_pause_ends_the_round_and_a_resumed_drive_launches_it_again(tmp_path: Path) -> None:
        E         At index 2 diff: "G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'" != 'G: PAUSE during task_round_1: no round in flight to end'
        tests/test_run_gates_drive.py:308: AssertionError
        ================== 4 failed, 1683 passed in 99.54s (0:01:39) ===================
```

**What was refused.** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round_on_pause` reads the process table by executing `PROCESS_TABLE_ARGV` (`("ps", "-A", "-ww", "-o", "pid=,pgid=,args=")`) through `_run` → `asyncio.create_subprocess_exec`. The `OSError` from that spawn is caught and narrated as `PAUSE_NOT_ENDED_LINE`. The log line shows `[Errno 1] Operation not permitted: 'ps'`, which means the `exec` itself was refused: `ps` never ran. On this host `/bin/ps` is installed setuid-root (`-rwsr-xr-x root wheel`). The gates run sandboxed (`launch-sandboxed-gates.sh`), and that sandbox refuses to execute a setuid binary. This is the `Operation not permitted` signature named in `plugin/agents/layer-implementer.md` → **A sandbox refusal is the boundary working, in every mode.** Checking the refused target confirms it: the failure is not a write outside the run copy. It is the sandbox refusing a process spawn the code under test makes for real.

**Why it is not fixable here.** The code's behaviour is correct. When the process table cannot be read, it narrates the refusal and lets the pause go ahead, which the module docstring requires ("It never raises, so the pause goes ahead"). The test expects the unsandboxed answer. Making the test pass on the branch would mean changing the code or the test so that it no longer spawns `ps`, for example a process-table seam the tests inject or a skip. Both are changes made to avoid a sandbox refusal, and this plan may not make that change unless an answer authorises it.

**The other three failures.** The log reports `4 failed` but prints only the test above. It does not name the other three. Reading the tree shows three more tests that spawn the real `ps` on PAUSE and assert on the line that follows it. They are the likely remainder, but the log does not confirm this. All three are in `devscene-flow-host/tests/test_gate_round.py`:
- `test_pause_ends_the_rounds_process_group_and_interrupts`, which expects `ended the round's process group`
- `test_pause_with_no_round_in_flight_is_narrated`, which expects `no round in flight to end`
- `test_a_supervisor_leading_no_group_is_not_ended`, which expects `does not lead its own process group`

`test_pause_mid_wait_ends_the_round_and_writes_the_g_pause` in `devscene-flow-host/tests/test_run_gates_run.py` also reaches `ps`, but it asserts no narrated PAUSE line, which fits it passing.

**Operator's remedy** (per the paragraph cited above). Lift the refusal through configuration rather than code. One way is to run gate 13 where the sandbox lets the gate execute `/bin/ps`: the named opt-out `sandbox.optOut` in `devscene.config.json` with its `reason` (for example *"gate 13j's devscene-flow-host PAUSE tests read the process table through setuid /bin/ps, which the gate sandbox refuses to execute"*), followed by `init --upgrade`. The other way is to run gate 13j by hand outside the sandbox and record the result. Alternatively, a person may answer that the branch should add a process-table seam the PAUSE tests inject in place of the real `ps`. That would be a code change made because of the sandbox, so it is planned only after an answer whose sentence authorises it for this failure.

## Source failures

- **Gate typecheck** (`commands.typecheck`): `exited 0`. No failure.
- **Gate test** (`commands.test`): `exited 1`. The only failing sub-gate is `13j devscene-flow-host tests`.
  - `13j devscene-flow-host tests`, test `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` (`tests/test_run_gates_drive.py:308`): *new this round* (no earlier log). Mapped to `## Not fixable on this branch` → 13j.
  - `13j devscene-flow-host tests`, the three further failures counted in `4 failed, 1683 passed` and not named in the log: *new this round* (no earlier log). Mapped to `## Not fixable on this branch` → 13j.
