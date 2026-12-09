### Task 1 — The gate launcher's `--stop` form, and a supervisor that sweeps on `TERM`

**Goal:** Give the run driver a way to stop an in-flight gate round's process group when a PAUSE arrives (decided 2026-12-01: *a pause during a gate round stops the worker's process group*). Add a third form to the main checkout's gate launcher, `launch-sandboxed-gates.sh --stop <target> <label>`. It finds the round's supervisor in the process table and sends `TERM` to that supervisor's process group. The supervisor still sweeps its placeholders when it is stopped this way.

**Where this layer stops.** This task changes the shipped template only, `cli/templates/scripts/launch-sandboxed-gates.sh`, and its suite. The self-adopted copy under `scripts/` is re-rendered by a chore after the merge, never by this branch. **Task 9** calls the form from the flow host: `bash <main>/<scriptsDir>/launch-sandboxed-gates.sh --stop <worktree> <label>` as a fixed argument vector. It reads only the exit status and the one stdout line defined below. No engine session ever issues `--stop`: the core's G.1 still says a session never stops a gate run (Task 3).

### Targets

- `cli/templates/scripts/launch-sandboxed-gates.sh`
- `cli/test/launch-sandboxed-gates.test.mjs`

**Work:**

- [ ] **The form, its checks and its exit map.**
  - Accept `--stop <target> <label>` beside `--supervise <target> <label>` in the argument parse (check 2). Validate the label against `HR_TEST_RUN_LABEL_PATTERN` the same way.
  - Run checks 1, 2 and 3, then check 6's target check (`hr_run_target_check_var`, refusing a linked worktree). Run nothing else of the launch path: no profile, lane, `bwrap` or preflight check.
  - The exit map gains two answers. `stopped`, exit `0`: a supervisor was found and its group was sent `TERM`. `none`, exit `5`: no such supervisor. A refusal stays exit `2` with one `launch-sandboxed-gates.sh: <reason>` stderr line and nothing on stdout.
  - Exits `3` and `4` keep their meanings and never come from `--stop`.
- [ ] **Finding the group in the process table, never in a lane file.**
  - Read `ps -A -o pid=,pgid=,args=` once. Take the one process whose `args` equal exactly `bash <this script's directory>/launch-sandboxed-gates.sh --supervise <target> <label>`, with `<target>` spelled as check 6 resolved it, and whose `pid` equals its `pgid`. That is the group leader the launch form's `exec setsid` makes.
  - A matching process that does not lead its own group (the launch form ran without `setsid`) is a refusal: `the supervisor of <label> does not lead its own process group`. Its group may be the caller's.
  - Send `kill -TERM -- -<pgid>`. Then wait, bounded by `HR_TEST_RUN_STALE_SECONDS`, for `kill -0 -- -<pgid>` to fail. Still alive at the bound is a refusal naming the group; nothing is sent after `TERM`.
  - Read no `.running`, `.verdict` or other file under `<target>` to choose a PID (`harness-runs/lessons.md` → *"An unsandboxed script takes its mode and the path of every trust input from a record the session cannot write"*).
- [ ] **The supervisor sweeps on `TERM`.**
  - In the `--supervise` branch, the placeholder list is built before `bwrap` runs. Trap `TERM` so the supervisor waits for `bwrap` to exit, runs `hr_placeholder_sweep_paths_var` over that list, and exits `143`.
  - Bash defers the trap until its foreground child exits. `bwrap` receives the group's `TERM` itself, so the sandbox's PID namespace ends with it.
  - A normal exit keeps today's sweep and status.
- [ ] **The header and the residuals.** Add the form to the header's `Usage:` and `Exit map:` blocks and to **THE CHECKS** (*"`--stop` runs checks 1–3 and 6"*). Add a `STOP, AND WHO ISSUES IT` paragraph covering these points:
  - It is issued only by the run driver, on a PAUSE during its wait (`docs/flow-graph-walker.md` → `### Phase G — the Run gates row`, written by Task 17).
  - The worker inside the sandbox is killed with the namespace, so its `.running` is left and its heartbeat goes stale. The next launch past `HR_TEST_RUN_STALE_SECONDS` starts a fresh run.
  - Residual: a session that issues the main checkout's `--stop` stops only its own branch's round.
- [ ] **`cli/test/launch-sandboxed-gates.test.mjs`.** Add cases to the existing suite with its recording `bwrap` stub and a gate stub that blocks until released:
  - **(v)** A started round, where the launch form found a real `setsid` on `PATH`, is stopped. `--stop` prints `stopped` and exits `0`. The supervisor's group is gone. No `.verdict` is written. Every placeholder the stub left is swept.
  - **(w)** With no round started, `--stop` prints `none` and exits `5`.
  - **(x)** A refusal: a bad label, and a linked-worktree target, each exits `2` with one stderr line and nothing on stdout.
  - **(y)** Where `setsid` is not on `PATH` (as on macOS), the supervisor does not lead its group. `--stop` refuses with the group-leader reason and the supervisor is still alive afterwards. Release the gate stub to end it.
  - The header's rule paragraph names the new form. Its *"Not covered"* paragraph names the real namespace teardown under a real `bwrap`, which no suite can show.

**Verification:**

- `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` passes: every earlier case unchanged, plus cases (v)–(y). Case (v) runs only where a real `setsid` resolves; where none does, case (y) stands in for it and asserts the refusal. Neither case is skipped silently.
- The launch form's stdout contract (`pending` / `in-session`, exits `3` / `4` / `2`) is byte-for-byte unchanged. Grep the diff for any change to the `echo pending` and `in_session` lines, and find none.

- **Deviations from plan:**
  - The process table is read with `ps -A -ww -o pid=,pgid=,args=`, not `ps -A -o …`: `-ww` (accepted by BSD and procps `ps`) lifts the column-width cut, so a long `args` cannot be truncated and miss the exact match.
  - Check 6's target resolution and `hr_run_target_check_var` moved into `lsg_target_check`. The stop form calls it, then `lsg_stop`, right after check 3, which skips checks 4 and 5 and check 6's job-mode registry read. The launch path calls it at check 6, so the check-4/5 and `in_session` lines stay byte-identical. The header says *"`--stop` runs checks 1–3 and 6 — of check 6, the target check alone"*.
  - **Assumption:** more than one group-leading supervisor for one `<target> <label>` is a refusal (`more than one supervisor of <label> leads its own process group`), never a `TERM` to each. The plan names "the one process" and leaves this open; reversible by changing one line in `lsg_stop`.
  - **Assumption:** a `kill -TERM` that fails because the group has already gone (the round ended between the `ps` read and the signal) answers `none`, exit 5. A failure while the group still answers `kill -0` is a refusal. Reversible in `lsg_stop`.
  - The suite's `bwrap` stub now traps `TERM`, waits for its command, leaves the same 0444 placeholder files it leaves on a normal exit, and exits 143. Without this, a stub killed by the group's `TERM` would leave `/dev/null` symlinks, which `hr_placeholder_leftover_var` never sweeps ("not a regular file"). Real bubblewrap's mount points are 0444 files either way.
  - `pathHidingBwrap` became `pathHiding(path, scratch, names)`, and the fixture took a `hide` option, so case (y) can shadow `setsid` out of a host `PATH` that has one. The fixture's teardown now writes `out/release` before it waits on `.running`, so a held gate stub (`STUB_GATE_HOLD`) is released when a case fails before releasing it. A first run without this waited 124 s in (y).
  - **Evidence downgrade — `/bin/ps` refused by the session sandbox.** Run here: `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` (macOS, inside Claude Code's sandbox). Result: `# tests 25`, `# pass 22`, `# fail 2`, `# skipped 1`. Every earlier case (a)–(u), (l), (m) passed, and (x) passed. (w) failed with the launcher's own refusal `launch-sandboxed-gates.sh: cannot read the process table with ps`. (y) failed in the suite's `supervisorsOf` with `bash: /bin/ps: Operation not permitted` (exit 126). Both failures are the session sandbox refusing to execute `/bin/ps`, not the change. (v) skipped, as designed, with `no setsid on PATH (as on macOS): case (y) stands in for (v)`. So the `TERM`/sweep/`stopped` path and the group-leader refusal were not executed in this session; they rest on reading the code. The Run gates phase's suite run verifies them. On a macOS host whose gates run in this sandbox, (w) and (y) fail the same way.
