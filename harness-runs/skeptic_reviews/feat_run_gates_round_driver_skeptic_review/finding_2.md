### 2. Any session can end another run's in-flight gate round through the launcher's `--stop` form; move ending a round on PAUSE into the run driver

**File:** `devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_stop` and its call in `run_gate_round` ("`await _stop(launcher, request)`"); `cli/templates/scripts/launch-sandboxed-gates.sh` → `lsg_stop`, the case arm "`--stop) mode=stop ;;`", the block "`if [ \"$mode\" = stop ]; then`" and the `usage=` string.
**Class:** Wrong behaviour
**Failure:** If a session of run A issues `bash <main>/<scripts_dir>/launch-sandboxed-gates.sh --stop <run copy of B> task_round_<j>` while a concurrent run B's gate round is in flight, then the launcher runs it outside A's sandbox, accepts B's run copy as its target, and sends `TERM` to B's supervisor's process group, which kills B's sandboxed gate run.

**Decided by the user** (`harness-runs/clarifications/feat_run_gates_round_driver/answer_1.md`, Q1 option (b)). The run driver's own code ends the round on a PAUSE. The launcher loses its `--stop` form, so the main checkout's `sandbox.excludedCommands` entry no longer offers the action to any session.

**Naming, binding on every step below.** This action ends a gate round on a PAUSE only. Nothing new or renamed may be called "stop": no `--stop`, no `STOP_*` name, no `_stop` name, and no "stop" in a narrated line. This keeps the action apart from the per-run `<stateDir>/STOP` and the global `AUTONOMOUS_STOP`. The names below are fixed.

**Problem (the proof behind it).**

- **The launcher runs unsandboxed for any session.** `cli/src/generators/sandboxProfile.ts` → `expectedSandbox` renders the main checkout's launcher, a `runsUnsandboxed` row in `cli/src/generators/outerLoopScripts.ts`, as `bash <path>:*`. That entry matches any arguments, `--stop` included.
- **Nothing ties `--stop`'s target to the caller.** `lsg_target_check` runs `hr_run_target_check_var`, and its clone arm accepts any run copy the run registry records.
- **So the action is gated only by an instruction.** The header says "no session issues it", but no structural check enforces that.

The run driver already runs outside any sandbox (`host/gate_round.py` launches the main checkout's launcher as a plain process). It already knows its own run copy (`GateRoundRequest.worktree`), so it can find the supervisor itself and signal it.

**Fix.**

1. **`host/gate_round.py`: the driver ends the round itself.**
   - Delete `STOP_FLAG`, `STOPPED_EXIT`, `NONE_EXIT`, `PAUSE_STOPPED_LINE`, `PAUSE_NONE_LINE`, `PAUSE_REFUSED_LINE` and `_stop`.
   - Add these constants:
     - `SUPERVISE_FLAG: Final = "--supervise"`
     - `PROCESS_TABLE_ARGV: Final = ("ps", "-A", "-ww", "-o", "pid=,pgid=,args=")`
     - `PAUSE_ENDED_LINE: Final = "G: PAUSE during {label}: ended the round's process group"`
     - `PAUSE_NO_ROUND_LINE: Final = "G: PAUSE during {label}: no round in flight to end"`
     - `PAUSE_NOT_ENDED_LINE: Final = "G: PAUSE during {label}: the round was not ended: {cause}"`
   - Import `os` and `signal`. Import `GATE_RUN_STALE_SECONDS` from `devscene_flow_host.records.gate_lane`.
   - Replace `await _stop(launcher, request)` with `await _end_round_on_pause(launcher, request, clock)`.
   - Add `async def _end_round_on_pause(launcher: Path, request: GateRoundRequest, clock: Callable[[], float]) -> None`. It never raises: every failure below narrates `PAUSE_NOT_ENDED_LINE` with the stated cause, then returns. The steps, in order:
     1. **The target.** `target = request.worktree.resolve(strict=True)`, which is the `cd -P … && pwd -P` form the launch form passes. On `OSError`, the cause is the error.
     2. **The supervisor's `args`.** `want = f"bash {os.path.abspath(launcher.parent)}/{LAUNCHER_SCRIPT} {SUPERVISE_FLAG} {target} {request.label}"`. This is exactly the `args` the launch form gives the supervisor (`bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label"`). `script_dir` there is the logical `pwd` of the directory of the path this driver passed to `bash`, which `os.path.abspath` reproduces.
     3. **The process table.** Run `PROCESS_TABLE_ARGV` once through `_run`.
        - On `OSError`, the cause is the error.
        - On a non-zero exit, the cause is `f"ps exited {answer.exit}"`.
     4. **The leader.** Parse each line with `re.fullmatch(r"\s*(\d+)\s+(\d+)\s+(.*?)\s*", line)` and keep the lines whose third group equals `want`. A line whose PID equals its PGID is a leader; any other kept line is a follower.
        - More than one leader: the cause is `f"more than one supervisor of {label} leads its own process group"`.
        - No leader and at least one follower: the cause is `f"the supervisor of {label} does not lead its own process group"`.
        - No leader and no follower: narrate `PAUSE_NO_ROUND_LINE` and return.
     5. **The signal.** `os.killpg(leader, signal.SIGTERM)`.
        - `ProcessLookupError`: narrate `PAUSE_NO_ROUND_LINE` and return.
        - Any other `OSError`: the cause is `f"cannot send TERM to the process group {leader}: {error}"`.
     6. **The wait.** `deadline = clock() + GATE_RUN_STALE_SECONDS`, then loop:
        - `os.killpg(leader, 0)` raising `ProcessLookupError` means the group is gone: narrate `PAUSE_ENDED_LINE` and return.
        - If `clock() >= deadline`, the cause is `f"the process group {leader} is still alive {GATE_RUN_STALE_SECONDS}s after TERM"`.
        - Otherwise `await asyncio.sleep(1)`.

        Nothing is sent after `TERM`, as before.
   - Rewrite the module docstring's PAUSE sentence and its "stop step" sentence to describe this function and its three narrated lines. State the three cases there, in these words:
     - "STOP or the kill switch leaves the round running: it is sandboxed, and its verdict is reused on resume."
     - "PAUSE ends the round's process group (decided 2026-12-01: free the machine while paused)."
     - "A session or driver failure leaves the detached round running, and G.0 on resume reuses its verdict or waits on it."

     Also state that the supervisor is found in the process table and never through a lane file, because a lane file is under the run copy, which the session writes. Change the docstring's first line to end with "end it on PAUSE".
2. **`cli/templates/scripts/launch-sandboxed-gates.sh`: remove the code of the `--stop` form.**
   - Delete `lsg_stop`, together with its comment line "`# STOP, AND WHO ISSUES IT (header). Called after `lsg_target_check`.`".
   - Delete the `--stop) mode=stop ;;` arm.
   - Delete the four-line block `if [ "$mode" = stop ]; then … fi`.
   - Drop ` | launch-sandboxed-gates.sh --stop <target> <label>` from `usage=`.

   Leave `lsg_target_check`, its call at check 6, the supervisor's `TERM` trap and every other line unchanged. The header comment is Finding 1's.
3. **Tests, `devscene-flow-host/tests/`:**
   - **`fake_launcher.py`.**
     - Delete `stopped()` and `none()`, their `StepKind` members, their branches in `_play` and their docstring line.
     - In `plant_launcher`, write this line into the planted launcher before its `exec` line: `if [ "${1-}" = --supervise ]; then trap 'exit 143' TERM; while :; do sleep 0.05; done; fi`. With it, a process started as `bash <launcher> --supervise <target> <label>` stays a `bash` carrying those exact `args`.
     - Add `start_supervisor(launcher: Path, worktree: Path, label: str) -> int`. It runs `[sys.executable, "-c", <program>]` and waits for it. The program forks; the child calls `os.setsid()` and then `os.execvp("bash", ["bash", <launcher>, "--supervise", <worktree resolved>, <label>])`; the parent prints the child's PID and exits. The helper returns that PID. The double fork reparents the stand-in, so the test process never holds it as an unreaped zombie that `killpg(…, 0)` would still see.
     - Have `plant_launcher` also return the launcher path, or expose `launcher_of(main_repo) -> Path`, so tests can pass it.
   - **`test_gate_round.py`.**
     - Replace `test_pause_stops_the_process_group_and_interrupts` with `test_pause_ends_the_rounds_process_group_and_interrupts`. Plant `[fake_launcher.pending()]`, start a supervisor stand-in for `task_round_1`, then plant PAUSE. Assert:
       - the result is `interrupted`;
       - the lines are `[_HEARTBEAT, "G: PAUSE during task_round_1: ended the round's process group"]`;
       - `_argv(record) == [f"{worktree} task_round_1"]`, so the launcher is never called on PAUSE;
       - `os.killpg(pid, 0)` raises `ProcessLookupError`.
     - Rename `test_pause_with_no_process_group_is_narrated` to `test_pause_with_no_round_in_flight_is_narrated`. Plant only `[fake_launcher.pending()]`. Expect `"G: PAUSE during task_round_1: no round in flight to end"`.
     - Replace `test_pause_with_a_refused_stop_is_narrated` with `test_a_supervisor_leading_no_group_is_not_ended`. Start the stand-in with plain `subprocess.Popen(["bash", <launcher>, "--supervise", <resolved worktree>, "task_round_1"])`, which shares the test's group, so it leads none. Assert:
       - the line is `"G: PAUSE during task_round_1: the round was not ended: the supervisor of task_round_1 does not lead its own process group"`;
       - the stand-in is still alive.

       Then terminate it and `wait()` it in a `finally`.
     - Add `test_the_supervisor_args_mirror_the_launcher`. It reads `cli/templates/scripts/launch-sandboxed-gates.sh` from the repository root, as `test_gate_lane.py` → `test_the_constants_mirror_the_bash_library` reads the library. It asserts that the file contains `bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label"` and no `--stop`. The assertion message names both files. This is one fixed file, so it is not a tree guard.
     - Update the module docstring: "stops the round's process group through `--stop` only on PAUSE" becomes "ends the round's process group itself only on PAUSE, never through the launcher".
   - **`test_run_gates_drive.py`** → `test_pause_stops_the_round_and_a_resumed_drive_launches_it_again`:
     - Rename it `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again`.
     - Drop `fake_launcher.stopped()` from its script, and drop `f"--stop {worktree} task_round_1"` from both `_argv` expectations.
     - Change its PAUSE line to `"G: PAUSE during task_round_1: no round in flight to end"`.
     - Change the comment above it to cite the new core wording, `"ends the round's process group on a PAUSE"`.
     - In the module docstring, change "PAUSE stops the round" to "PAUSE ends the round".
   - **`test_run_gates_run.py`** → `test_pause_mid_wait_stops_the_round_and_writes_the_g_pause`: rename it `test_pause_mid_wait_ends_the_round_and_writes_the_g_pause`. Make the same `stopped()` and `_argv` edits. In the module docstring, change "PAUSE mid-wait stops the round" to "ends the round", and change "launch, wait and stop step" to "launch, wait and end-on-pause step".
4. **Tests, `cli/test/launch-sandboxed-gates.test.mjs`:**
   - Delete cases (v), (w), (x) and (y), and the helpers that only they use: `hostSetsidDir`, `supervisorsOf`, `alive` and `heldRound`. Keep any helper another case still calls.
   - Add case `(v) the --stop form is gone: it is refused as bad usage and starts nothing`. Call `f.launch(['--stop', f.dir, LABEL])` and `assertRefusal(…, 'usage: launch-sandboxed-gates.sh')`, then `assert.equal(existsSync(f.record), false)`.
   - In the header comment, replace the `--stop answers …` sentence with one stating that the launcher has no stop form and that ending a round on PAUSE is the run driver's (`host/gate_round.py`). Drop "Nor the PID namespace's teardown when a real `bwrap` takes `--stop`'s `TERM`."
5. **Prose that describes the driver's handling:**
   - **`docs/flow-graph-walker.md`** → `### Phase G — the Run gates row`. Replace the bullet "**STOP and the kill switch leave the round running; a PAUSE stops its process group** (decided 2026-12-01). …" with a bullet headed "**What ends the round, case by case** (decided 2026-12-01; the round-end moved into the driver 2026-12-09)". It states the three cases of step 1's docstring and says the PAUSE case is `host/gate_round.py` → `_end_round_on_pause`. That function finds the supervisor in the process table, never in a lane file, and sends `TERM` to its process group; the supervisor sweeps its placeholders on `TERM`. Keep the `no run in flight` relaunch sentence. Keep the **Reason:** sentence, and add to it: "and the round is ended by the driver, never through the launcher, because the launcher's `sandbox.excludedCommands` entry admits any arguments from any session, and nothing there can tie a target to its caller."
   - **`plugin/instructions/plan_orchestration_instructions_core.md`, line beginning "On the opt-in script-driven planning path".** Replace "A PAUSE during the wait stops the round's process group through the launcher's `--stop` form; STOP and the kill switch end the wait and leave the round running." with "STOP and the kill switch end the wait and leave the round running; a PAUSE during the wait ends the round's process group, which the driver finds and signals itself; a session or driver failure leaves the detached round running, and G.0 on resume reuses its verdict or waits on it."
   - **The same file, bullet "A gate run in flight is never stopped or re-launched".** Replace "which stops the round's process group on a PAUSE" with "which ends the round's process group on a PAUSE".
   - **`devscene-flow-host/README.md`, the `host` bullet.** Replace "stops the round's process group through `--stop` on PAUSE" with "ends the round's process group itself on PAUSE (`_end_round_on_pause`)".

Run the test files this fix edits through `<test_file_cmd>`: `devscene-flow-host/tests/test_gate_round.py`, `test_run_gates_drive.py`, `test_run_gates_run.py` and `cli/test/launch-sandboxed-gates.test.mjs`. Nothing else; the full suite runs in the Run gates phase.

**Deviations from plan:** (`devscene-flow-host` layer)
- **Assumption:** step 1.6's wait loop also catches an `OSError` other than `ProcessLookupError` from `os.killpg(leader, 0)` and narrates `PAUSE_NOT_ENDED_LINE` with `cannot probe the process group {leader}: {error}` — the plan states the function never raises but names no cause for this case; reversible by rewording that one cause.
- **Assumption:** `fake_launcher.start_supervisor`'s forked child points fds 0–2 at `os.devnull` before `execvp`, so `subprocess.run` capturing the parent's stdout is not held open by the stand-in; the plan's program does not say so, and without it the helper hangs.
- **Evidence downgrade — the `ps` read refused by this session's sandbox.** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_round.py` and `… tests/test_run_gates_drive.py` run under the session's Seatbelt sandbox, where executing `ps` is refused: every PAUSE case narrated `G: PAUSE during task_round_1: the round was not ended: [Errno 1] Operation not permitted: 'ps'`. So `test_pause_ends_the_rounds_process_group_and_interrupts`, `test_pause_with_no_round_in_flight_is_narrated`, `test_a_supervisor_leading_no_group_is_not_ended` (`test_gate_round.py`) and `test_pause_ends_the_round_and_a_resumed_drive_launches_it_again` (`test_run_gates_drive.py`) failed on that refusal alone, and step 1's leader/follower/no-round/`killpg` paths rest on reading `_end_round_on_pause`, not on a run. The run driver runs unsandboxed in a real run; the Run gates phase's suite run verifies them where `ps` is permitted. `test_run_gates_run.py` passed (11/11) — its PAUSE case asserts no narrated line.
- **Pending on later layers and Finding 1:** `test_gate_round.py` → `test_the_supervisor_args_mirror_the_launcher` fails at this layer: `cli/templates/scripts/launch-sandboxed-gates.sh` still holds `--stop` (the `cli` layer's step 2 removes the code; the header comment's `` `--stop` form `` mention is Finding 1's edit). It passes only once both land.

**Deviations from plan:** (`cli` layer)
- **Assumption:** `cli/test/launch-sandboxed-gates.test.mjs` → `launcherFixture`'s teardown comment cited `{@link heldRound}`, a deleted helper; it now cites `STUB_GATE_HOLD` instead. `GATE_STUB`'s hold branch and the teardown's `release` write are kept, though no remaining case sets `STUB_GATE_HOLD`, because step 4 deletes only the four named helpers. Reversible by dropping both.
- **Left for Finding 1:** the launcher's header comment still describes the `--stop` form, its exit map entries `0 stopped` and `5 none`, and "STOP, AND WHO ISSUES IT", because step 2 assigns the header to Finding 1. Until that lands, `test_gate_round.py` → `test_the_supervisor_args_mirror_the_launcher` still finds `--stop` in the file.

**Deviations from plan:** (`general` layer)
- `docs/watcher.md` → the `launch-sandboxed-gates.sh` row of the scripts table also described the `--stop <target> <label>` form, its `stopped` / `none` answers and "Only the run driver issues `--stop`"; step 5 does not name it, but step 2 removes that form, so the row now states that the launcher has no form that ends a round and that the run driver ends it on PAUSE (`host/gate_round.py` → `_end_round_on_pause`).
- The self-adopted `scripts/launch-sandboxed-gates.sh` carries no `--stop` (it predates the form), so it needed no edit.
