### 1. The run driver leaves the gate round running on STOP and the kill switch; only PAUSE ends it

**File:** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` (`run_gate_round`) — "if signals.stop_requested() or kill_switch_present(request.main_repo):"

**Class:** Wrong behaviour

**Failure:** If the run driver's `run_gate_round` reads STOP (`<stateDir>/STOP`) or the kill switch (`AUTONOMOUS_STOP`) on a poll of its wait, then it returns `interrupted` with the round's `--supervise` process group still alive, which `devscene-flow-host/tests/test_gate_round.py` → `test_stop_interrupts_and_leaves_the_round_running` and `test_the_kill_switch_interrupts_and_leaves_the_round_running` assert today, against the user's requirement that STOP, the kill switch and PAUSE each end the round.

## Problem

In the poll loop of `run_gate_round`, STOP and the kill switch share one check, `if signals.stop_requested() or kill_switch_present(request.main_repo):`, which returns `GateRoundResult(kind="interrupted", line=None)` straight away. Only the PAUSE check after it runs `_end_round_on_pause` first. So the detached, sandboxed round keeps running while the run is halted.

The user's requirement: STOP and the kill switch halt the run until someone resumes it, just as PAUSE does, so the round should be ended on all three. Nothing useful is lost. On resume, G.0 derives the label from the tree, and the launcher's `run-test-suite.sh` reuses a finished verdict, joins a live run or starts a dead one again. That is the route `devscene-flow-host/tests/test_run_gates_drive.py` → `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` already takes for PAUSE. Only a session or driver failure should leave the detached round running.

The current "case by case" wording appears in six places, and each one states the old split: the module docstring of `host/gate_round.py`, `devscene-flow-host/README.md`, the launcher template's header and `ENDING A ROUND ON PAUSE` paragraph, `docs/watcher.md`, `docs/flow-graph-walker.md`, and two places in the plugin core.

**Out of scope, per the user:** the engine session's own in-session G.1 wait. Its never-stopped rule stays as written in `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`. Do not change that section's bullet that opens "The number of `--wait` calls is not capped" (its "The STOP check on every re-issue is how a human ends the wait. It does not stop the suite" stays). Also do not change the main checkout's generated `scripts/launch-sandboxed-gates.sh`, which is `init`'s output in this checkout. Only the template `cli/templates/scripts/launch-sandboxed-gates.sh` is edited.

## Fix

The PAUSE narration stays byte-identical (`G: PAUSE during <label>: …`). Every edit below is either a code change in `host/gate_round.py` or a wording change that follows from it.

### devscene-flow-host — `devscene-flow-host/src/devscene_flow_host/host/gate_round.py`

- [ ] **Rename the step.** Rename `_end_round_on_pause` to `_end_round`. The name must not be pause-specific, and must never say "stop", so it stays apart from the per-run `<stateDir>/STOP` and `AUTONOMOUS_STOP`. Give it one more parameter, `trigger: str`, the name of the signal that triggered it, and keep its body otherwise as it is: the same process-table read, supervisor match, `TERM`, wait of up to `GATE_RUN_STALE_SECONDS`, and never raising.
- [ ] **Name the trigger in the narration.** Replace the three narration constants with trigger-carrying ones. Use `{trigger}` where `PAUSE` stood:
  - `PAUSE_ENDED_LINE` becomes `ROUND_ENDED_LINE: Final = "G: {trigger} during {label}: ended the round's process group"`
  - `PAUSE_NO_ROUND_LINE` becomes `NO_ROUND_TO_END_LINE: Final = "G: {trigger} during {label}: no round in flight to end"`
  - `PAUSE_NOT_ENDED_LINE` becomes `ROUND_NOT_ENDED_LINE: Final = "G: {trigger} during {label}: the round was not ended: {cause}"`

  `_end_round` formats each with its `trigger` argument. The trigger values are the signal files' own names, imported from `devscene_flow_host.host.run_control`: `STOP_FILE` (`"STOP"`), `KILL_SWITCH_FILE` (`"AUTONOMOUS_STOP"`) and `PAUSE_FILE` (`"PAUSE"`). Add the first two to the existing `from devscene_flow_host.host.run_control import (...)` beside `PAUSE_FILE`.
- [ ] **Split the combined check in `run_gate_round`'s poll loop.** Keep the order STOP, then the kill switch, then PAUSE, then the lane. Each check awaits `_end_round(launcher, request, clock, read_process_table, <trigger>)` and then returns `GateRoundResult(kind="interrupted", line=None)` as today:
  - `signals.stop_requested()` passes `STOP_FILE`.
  - `kill_switch_present(request.main_repo)` passes `KILL_SWITCH_FILE`.
  - `pause.exists()` passes `PAUSE_FILE`.
- [ ] **Module docstring:**
  - First line: "Runs one Run gates round as G.1 does: launch it, wait on its lane, end it on STOP, the kill switch or PAUSE."
  - The rule paragraph: STOP (`FileRunSignals.stop_requested`), the kill switch (`kill_switch_present`) and PAUSE (`<worktree>/<stateDir>/PAUSE`) are checked in that order on each poll. Each one runs `_end_round` naming that signal, then returns `interrupted`.
  - "What ends the round, case by case": two bullets.
    - STOP, the kill switch and PAUSE each end the round's process group. Each halts the run until someone resumes it, so the round is ended to free the machine. On resume, G.0 derives the label from the tree, and the launcher reuses a finished verdict, joins a live run or starts a dead one again. Date it: decided 2026-12-01 for PAUSE, extended to STOP and the kill switch 2026-12-09.
    - A session or driver failure leaves the detached round running (unchanged).
  - The `_end_round_on_pause` paragraph becomes the `_end_round` paragraph, naming `ROUND_ENDED_LINE`, `NO_ROUND_TO_END_LINE` and `ROUND_NOT_ENDED_LINE`, each carrying the trigger's name. Its closing sentences become: "It never raises, so the halt goes ahead and a round left running is found live by the next launch. The launcher is never called to end a round."

### devscene-flow-host — tests and README

- [ ] `devscene-flow-host/tests/test_gate_round.py`:
  - **Header.** "ends the round's process group itself only on PAUSE, never through the launcher" (wrapped across the docstring's third and fourth lines) becomes "ends the round's process group itself on STOP, the kill switch and PAUSE, never through the launcher".
  - **Replace `test_stop_interrupts_and_leaves_the_round_running`** with `test_stop_ends_the_rounds_process_group_and_interrupts`. Model it on `test_pause_ends_the_rounds_process_group_and_interrupts`, which starts a supervisor through `fake_launcher.start_supervisor` and passes a `read_process_table` naming it. Plant `<worktree>/harness-runs/STOP` instead of PAUSE, and assert:
    - `result == GateRoundResult(kind="interrupted", line=None)`
    - `lines == [_HEARTBEAT, "G: STOP during task_round_1: ended the round's process group"]`
    - the launcher's argv record is unchanged
    - `os.killpg(pid, 0)` raises `ProcessLookupError`
  - **Replace `test_the_kill_switch_interrupts_and_leaves_the_round_running`** with `test_the_kill_switch_ends_the_rounds_process_group_and_interrupts`, built the same way but planting `<main>/harness-runs/AUTONOMOUS_STOP`. The expected narration is `"G: AUTONOMOUS_STOP during task_round_1: ended the round's process group"`.
  - **Add `test_stop_is_answered_before_pause`.** Plant both STOP and PAUSE, with an empty process table (`ProcessTable(exit=0, stdout="")`). Assert `lines == [_HEARTBEAT, "G: STOP during task_round_1: no round in flight to end"]`.
  - **Assertion message.** In `test_the_supervisor_args_mirror_the_launcher`, the message's `_end_round_on_pause` becomes `_end_round`.
  - The existing PAUSE cases keep their expected lines unchanged.
- [ ] `devscene-flow-host/tests/test_run_gates_drive.py`:
  - **Rename `test_stop_mid_wait_halts_without_stopping_the_round`** to `test_stop_mid_wait_ends_the_round_and_halts`. Its process table is `_empty_process_table`, so the narration gains `"G: STOP during task_round_1: no round in flight to end"`. Assert it as the line just before the existing halt line (`lines[-2:]`), the way the PAUSE route's lines are listed in `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again`.
  - **Route 9's comment** currently quotes G.1's in-session "The STOP check on every re-issue … It does not stop the suite". Replace that quote with the driver paragraph's new sentence (below).
  - **Route 8's comment** quotes G.1's "The one exception is the run driver's own wait…". Update it to the new wording of that sentence (below).
  - **Module header.** "STOP halts" becomes "STOP ends the round and halts".
- [ ] `devscene-flow-host/tests/test_run_gates_run.py`:
  - **Header.** "STOP and the kill switch mid-wait halt" becomes "STOP and the kill switch mid-wait end the round and halt". In "Deliberately not covered", "end-on-pause step" becomes "round-ending step".
  - **`test_stop_mid_wait_is_stop`.** Add `assert lines[-2] == "G: STOP during task_round_1: no round in flight to end"`.
  - **`test_the_kill_switch_mid_wait_is_kill_switch`.** Add `assert lines[-2] == "G: AUTONOMOUS_STOP during task_round_1: no round in flight to end"`.

  Both suites plant `_empty_process_table`, so no supervisor is found.
- [ ] `devscene-flow-host/tests/test_run_gates.py`:
  - **Keep the suite off the host's `ps`.** `test_a_stop_is_interrupted` now reaches `_end_round`, which would read the host's real `ps` through `RunGatesFunctions`' default reader. In `_run`, pass `read_process_table=` an `async` reader returning `ProcessTable(exit=0, stdout="")`, imported from `devscene_flow_host.host.gate_round`.
  - **Header.** "Deliberately not covered" says "PAUSE stop"; it becomes "round-ending step".
- [ ] `devscene-flow-host/README.md`, the `host` bullet: "ends the round's process group itself on PAUSE (`_end_round_on_pause`)" becomes "ends the round's process group itself on STOP, the kill switch or PAUSE (`_end_round`)".

**Deviations from plan:** (devscene-flow-host layer)
- The docstring first line the plan gives ("Runs one Run gates round as G.1 does: … end it on STOP, the kill switch or PAUSE.") is 111 characters with its opening quotes, over `ruff`'s `line-length = 100` (`devscene-flow-host/pyproject.toml`); implemented with the same words wrapped after "the kill".
- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` still said "PAUSE stop" in its "Deliberately not covered" bullet and "PAUSE's process-table reader" in `RunGatesRequest`'s docstring, which this change made stale; reworded to "round-ending step" and "the round's process-table reader". Not listed in the plan.
- **Assumption:** `test_the_kill_switch_ends_the_rounds_process_group_and_interrupts` creates `<main>/harness-runs` with `exist_ok=True` where the replaced test used `parents=True` alone; harmless either way and reversible.

### cli — `cli/templates/scripts/launch-sandboxed-gates.sh` (comments only)

- [ ] **Header `Used by` paragraph.** The parenthetical "(ENDING A ROUND ON PAUSE)" becomes "(ENDING A ROUND)". It is wrapped across two comment lines, after "never asks it to end a round".
- [ ] **The paragraph opening `# ENDING A ROUND ON PAUSE.`** Rename it `# ENDING A ROUND.` Its sentence becomes: "The run driver ends one on STOP, the kill switch or a PAUSE during its wait, itself (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round`)." Delete "STOP and the kill switch leave a round running." Keep the session-or-driver-failure sentence and the rest of the paragraph (the `args` contract, why no ending form is offered) as written.

### plugin — `plugin/instructions/plan_orchestration_instructions_core.md`

- [ ] **`## Phase G — Run gates`, the paragraph opening "On the opt-in script-driven planning path the run driver".** Replace "STOP and the kill switch end the wait and leave the round running; a PAUSE during the wait ends the round's process group, which the driver finds and signals itself;" with "STOP, the kill switch and a PAUSE during the wait each end the round's process group, which the driver finds and signals itself;". Keep the rest of the sentence ("a session or driver failure leaves the detached round running, and G.0 on resume reuses its verdict or waits on it.") as it is.
- [ ] **`### G.1 Run the gates`, the bullet opening "**A gate run in flight is never stopped or re-launched".** Its sentence "The one exception is the run driver's own wait, which ends the round's process group on a PAUSE" becomes "The one exception is the run driver's own wait, which ends the round's process group on STOP, the kill switch or a PAUSE". Keep the parenthetical citation and "this bullet still binds every session" unchanged. No other G.1 text changes.

### general — `docs/`

- [ ] **`docs/watcher.md`, the `launch-sandboxed-gates.sh` row of the scripts table.** "It has no form that ends a round: on a PAUSE during its wait, the run driver ends the round's process group itself (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round_on_pause`; the script's `ENDING A ROUND ON PAUSE`)" becomes "It has no form that ends a round: on STOP, the kill switch or a PAUSE during its wait, the run driver ends the round's process group itself (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round`; the script's `ENDING A ROUND`)".
- [ ] **`docs/flow-graph-walker.md`, the bullet opening "**What ends the round, case by case**"** under the `feat_run_gates_round_driver` decision. Change it as follows:
  - Replace "STOP or the kill switch leaves the round running: it is sandboxed, and its verdict is reused on resume. PAUSE ends the round's process group (decided 2026-12-01: free the machine while paused)." with: "STOP, the kill switch and PAUSE each end the round's process group (decided 2026-12-01 for PAUSE, extended to STOP and the kill switch 2026-12-09 at user review): each halts the run until someone resumes it, so the machine is freed, and on resume G.0 derives the label from the tree and the launcher reuses a finished verdict, joins a live run or starts a dead one again."
  - Keep the session-or-driver-failure sentence.
  - "The PAUSE case is `… → _end_round_on_pause`" becomes "The round-ending step is `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round`, naming the signal in its narration".
  - Keep the **Reason:** as written.
