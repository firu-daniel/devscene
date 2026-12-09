### Task 9 — Run one gate round: launch, wait on the lane, stop on PAUSE

**Goal:** The host code that does G.1 for the driver. It starts the round through the **main checkout's** `launch-sandboxed-gates.sh`, then waits for the verdict by reading the round's lane, checking STOP, the kill switch and PAUSE on every poll. On a PAUSE it stops the round's process group through the launcher's `--stop` form. It narrates G.1's heartbeat and verdict lines byte for byte. A periodic `pending` line keeps the watcher's stall watchdog from reading a 40-minute wait as a hang: the watchdog measures silence from the run log's mtime and kills at `STALL_KILL_SECS`, 2700 by default (`cli/templates/scripts/autonomous-watcher.sh` → `check_stalled_runs`).

**Depends on:**
- **Task 1**, the launcher's forms and exit map.
  - `launch-sandboxed-gates.sh <target> <label>` prints `pending` with exit `3`, or `in-session` with exit `4`, or nothing on stdout with exit `2` and one `launch-sandboxed-gates.sh: <reason>` stderr line.
  - `launch-sandboxed-gates.sh --stop <target> <label>` prints `stopped` with exit `0`, or `none` with exit `5`, or refuses with exit `2` and one stderr line.
- **Task 6**, `records/gate_lane.py` → `read_gate_lane(repo_root, state_dir, branch, label, *, now) -> GateLane`. `GateLane.kind` is `"pass"`, `"fail"`, `"pending"` or `"no_run"`; `GateLane.line` is the verdict line on `pass` / `fail`.

**Where this layer stops.** This module returns a result or raises `GateRoundError`. **Task 10**'s `run_gate_round` function maps the result to the graph's outcomes: `pass` → `passed`, `fail` → `failed`, `in_session` → `in_session`, `interrupted` → `interrupted`. It maps `GateRoundError` to `Failed("agent", <its message>)`. No graph, walk or ledger is touched here. It never runs the run copy's `run-test-suite.sh` in any form: gates never run unsandboxed, and a run-copy script is session-written.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` (new)
- `devscene-flow-host/tests/test_gate_round.py` (new)
- `devscene-flow-host/tests/fake_launcher.py` (new) — the test-support planter Tasks 10, 12 and 13 import

**Work:**

- [ ] **Constants, path, request and docstring.** The module docstring states the rule this task sets out. Under *"Deliberately not covered"* it lists: deciding the round and its arm (`host/gate_rounds.py`); the pause record and the halt (GraphScene's signals and the row runner); the launcher's reuse of a finished verdict (`ONE RUN PER LABEL`).
  - `LAUNCHER_SCRIPT = "launch-sandboxed-gates.sh"`; `STOP_FLAG = "--stop"`; `GATES_HEARTBEAT = "[G · gates · round {gate_round}] → run-test-suite.sh"`; `GATES_VERDICT = "[G · gates · round {gate_round}] {verdict}"`. The last two are G.1 steps 1 and 4 of `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, and Task 11 holds them there.
  - `GATE_POLL_SECONDS = 5.0` and `GATE_PENDING_SECONDS = 60.0`, the wait form's slice.
  - `GATE_POLL_ENV = "PD_GATE_POLL_SECS"`, a test-only override read as `host/run_control.py` → `backoff_seconds` reads `PD_BACKOFF_SECS`: digits only, capped at `GATE_POLL_SECONDS`, `0` meaning no sleep (`harness-runs/lessons.md` → *"When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override capped at the production value"*).
  - `launcher_path(main_repo) -> Path` places the launcher under the main checkout's `scriptsDir`, as `host/commit_points.py` → `commit_wrapper_path` places the commit wrapper.
  - A frozen `GateRoundRequest(main_repo, worktree, state_dir, branch, label, gate_round, narrate, environ)`. A frozen `GateRoundResult(kind: Literal["pass", "fail", "in_session", "interrupted"], line: str | None)`. `GateRoundError(Exception)` carries one line.
- [ ] **`async run_gate_round(request, *, clock=time.time) -> GateRoundResult`.**
  - Narrate `GATES_HEARTBEAT`. Run `bash <launcher> <worktree> <label>` as a fixed argument vector with `asyncio.create_subprocess_exec`: no shell, the request's `environ`, stdout and stderr captured.
  - Exit `4` with `in-session` → narrate `G: the launcher answered in-session, so the engine session runs this round` and return `in_session`.
  - Exit `2` → raise `GateRoundError(<the stderr line>)`.
  - Any exit or stdout but those and `3`/`pending` → raise naming the exit and stdout.
  - Then poll until a result: STOP (`host/run_control.py` → `FileRunSignals(worktree, state_dir).stop_requested()`) or the kill switch (`kill_switch_present(main_repo)`) first → `interrupted`, the round left running. Then PAUSE (`<worktree>/<state_dir>/` + `run_control.PAUSE_FILE` exists) → the stop step below, then `interrupted`. Then `read_gate_lane`:
    - `pass` / `fail` → narrate `GATES_VERDICT` with the line and return it.
    - `pending` → narrate `GATES_VERDICT` with `pending` once each `GATE_PENDING_SECONDS` since the last line.
    - `no_run` → the first time in this call, narrate `G: no run in flight for <label>; launching it once more`, then issue the launch again with the same handling. The second time → raise `GateRoundError("no run in flight for <label>")` (`harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded"*).
- [ ] **The stop step on PAUSE.** Run `bash <launcher> --stop <worktree> <label>`, then narrate one line, decided 2026-12-01 (*a pause during a gate round stops the worker's process group*):
  - `stopped` → `G: PAUSE during <label>: stopped its process group`;
  - `none` → `G: PAUSE during <label>: no process group to stop`;
  - a refusal → `G: PAUSE during <label>: the stop was refused: <stderr line>`.
  - Never raise here: the pause goes ahead. A round left running is found live by the next launch.
- [ ] **`tests/fake_launcher.py`**, a test-support module whose docstring states its rule (`.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, *"A test-support module"*).
  - `plant_launcher(main_repo, worktree, state_dir, branch, script: Sequence[LauncherStep]) -> Path` writes `devscene.config.json` and an executable `<scriptsDir>/launch-sandboxed-gates.sh` under the planted main checkout. The script appends each argv line to a record file the function returns, and plays `script` one step per invocation.
  - `LauncherStep` is one of: `pending`, which writes `.running` now and `.verdict` with a given line after a given number of the driver's polls; `pending_dead`, which writes no `.running`; `in_session`; `refuse(<reason>)`; `stopped`; `none`.
  - It writes `.running` and `.verdict` under the lane exactly as `run-test-suite.sh`'s worker does (`harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer write the field too"*).
- [ ] **`tests/test_gate_round.py`.** Its header names its rule. Plant through `fake_launcher.plant_launcher` and set `PD_GATE_POLL_SECS=0`. One case each:
  - `pending` then `pass`;
  - `pending` then `fail <log>`;
  - `in-session`;
  - a refusal, raising with the exact stderr line;
  - STOP present → `interrupted`, with no `--stop` in the argv record;
  - the kill switch → the same;
  - PAUSE → `interrupted`, with `--stop <worktree> <label>` recorded;
  - PAUSE with `--stop` answering `none` and with a refusal, each narrated exactly;
  - one `no_run` then a relaunch reaching `pass`;
  - two `no_run` reads raising;
  - the narration lines compared as literals, `[G · gates · round 1] → run-test-suite.sh` first.
  - Drive async code with `asyncio.run(…)`, and assert no duration.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_round.py` passes.
- `grep -n "run-test-suite.sh" devscene-flow-host/src/devscene_flow_host/host/gate_round.py` finds the script named only inside the `GATES_HEARTBEAT` literal and docstring prose, never in an argument vector.

**Deviations from plan:**
- `fake_launcher.pending(line, after)` writes `.verdict` after `after` slices of `POLL_SLICE_SECONDS` (0.05 s) from a detached writer, or at once when `after` is 0, rather than after `after` of the driver's polls. The fake is a separate process and cannot observe the driver's reads; Tasks 10, 12 and 13 cannot inject the clock, so a count tied to `clock` would not reach them. No test asserts a pending count against it: the pending-cadence case writes its verdict from its own injected `clock` instead. `pending()` with no line claims `.running` and never writes a verdict, for the STOP, kill-switch and PAUSE cases.
- Two cases beyond the plan's list: the `GATE_PENDING_SECONDS` cadence (two `pending` lines across a fake clock), and `gate_poll_seconds`'s digits-only cap on `PD_GATE_POLL_SECS`.
- **Assumption:** the launcher runs with the main checkout as its working directory; the plan names none, the launcher places its main checkout from its own path, and changing it is one argument.
- **Assumption:** a `RecordError` from `read_gate_lane` (a verdict file holding no verdict line) propagates unwrapped rather than becoming `GateRoundError`; Task 10 can wrap it, and the module docstring states it.
- **Assumption:** a `--stop` answer that is neither `stopped`/0, `none`/5 nor a refusal with a stderr line, or a spawn `OSError`, is narrated as a refusal naming the exit and stdout (or the error), so the stop step never raises.
