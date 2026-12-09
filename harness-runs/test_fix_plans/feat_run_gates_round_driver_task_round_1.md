# Test Fix Plan: feat_run_gates_round_driver — task round 1

## Context

- **Branch:** `feat_run_gates_round_driver`
- **Test log:** `harness-runs/test_run_logs/feat_run_gates_round_driver/task_round_1.log`
- **Earlier logs:** none. This is round 1, so every failure is *new this round*.
- **Summary:** The typecheck gate passed (`exited 0`). In the test gate, sub-gate `13j devscene-flow-host tests` failed with `4 failed, 1683 passed`, because the gate sandbox refused to execute the host's setuid `/bin/ps`, which `_end_round_on_pause` spawns on PAUSE.
- **Park answer applied:** `harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md` chose option (c). It authorises an injectable process-table reader that defaults to the real `ps` read, and stand-ins in the PAUSE tests, "so no test depends on the host's real `ps`". It also says not to lift the sandbox and not to add a `sandbox.optOut` entry. The failure that was not fixable is therefore converted into Findings 1–4.
- **A discrepancy in the question, resolved by the answer's stated aim:** `question_2.md` placed the one test the log names in `devscene-flow-host/tests/test_gate_round.py`. The log (`tests/test_run_gates_drive.py:308`) and the tree both put it in `devscene-flow-host/tests/test_run_gates_drive.py`, which reaches the round through the Run gates row. The answer's aim, that no test depends on the host's real `ps`, covers that test. Finding 4 threads the same reader through to it.

The log's two `SKIPPED` lines (`13d Python container tests`, `14d zizmor over the rendered workflows`) and its `== gates this script cannot run` list are neither failures nor passes. They yield no entry.

## Phase 2 Readiness — Ordered Fix List

This list is the **single source of truth** for the fix loop. It is walked top to bottom, and the commit step flips each entry as its fix lands. `[ ]` markers anywhere else, including the sub-step bullets inside the per-finding files, are informational only.

1. [x] **Finding 1** — Add an injectable process-table reader to `gate_round.py` (defaulting to the real `ps` read); the process-group PAUSE test passes a stand-in. _(layer: devscene-flow-host)_
2. [ ] **Finding 2** — `test_pause_with_no_round_in_flight_is_narrated` passes an empty process-table stand-in. _(layer: devscene-flow-host)_
3. [ ] **Finding 3** — `test_a_supervisor_leading_no_group_is_not_ended` passes a stand-in table whose supervisor leads no group. _(layer: devscene-flow-host)_
4. [ ] **Finding 4** — Thread the reader through `RunGatesRequest` and `RunGatesFunctions`; the drive's PAUSE tests pass a stand-in. _(layer: devscene-flow-host)_

## Must Fix

### 1. Give `_end_round_on_pause` an injectable process-table reader, and have the process-group PAUSE test pass a stand-in
→ [finding_1.md](feat_run_gates_round_driver_task_round_1/finding_1.md)

### 2. Have `test_pause_with_no_round_in_flight_is_narrated` pass an empty process-table stand-in
→ [finding_2.md](feat_run_gates_round_driver_task_round_1/finding_2.md)

### 3. Have `test_a_supervisor_leading_no_group_is_not_ended` pass a stand-in table whose supervisor leads no group
→ [finding_3.md](feat_run_gates_round_driver_task_round_1/finding_3.md)

### 4. Thread the process-table reader through the Run gates row, and have the drive's PAUSE tests pass a stand-in
→ [finding_4.md](feat_run_gates_round_driver_task_round_1/finding_4.md)

## Not fixable on this branch

None remaining.

Park answer consumed: harness-runs/clarifications/feat_run_gates_round_driver/answer_2.md

## Source failures

- **Gate typecheck** (`commands.typecheck`): `exited 0`. No failure.
- **Gate test** (`commands.test`): `exited 1`. The only failing sub-gate is `13j devscene-flow-host tests` (`4 failed, 1683 passed`).
  - `13j devscene-flow-host tests`, test `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` (`tests/test_run_gates_drive.py:308`): *new this round*. Mapped to Finding 4.
  - `13j devscene-flow-host tests`, the three further failures counted in `4 failed` that the log does not name: *new this round*. They are inferred from the tree, without confirmation from the log, to be the three PAUSE tests in `devscene-flow-host/tests/test_gate_round.py` that reach the real `ps`. They are mapped to Finding 1 (`test_pause_ends_the_rounds_process_group_and_interrupts`), Finding 2 (`test_pause_with_no_round_in_flight_is_narrated`) and Finding 3 (`test_a_supervisor_leading_no_group_is_not_ended`).
