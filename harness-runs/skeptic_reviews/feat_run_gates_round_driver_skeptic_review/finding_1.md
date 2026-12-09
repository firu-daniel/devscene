### 1. The `--stop` residual says a session can stop only its own branch's round, but the form accepts any registered run copy

**File:** `cli/templates/scripts/launch-sandboxed-gates.sh` (the header paragraph `STOP, AND WHO ISSUES IT`) — "Residual: a session that issues the main checkout's `--stop` stops only its own branch's round."; also the header's `Used by:` lines — "`--stop` form, by the run driver alone", and `docs/watcher.md` → the `launch-sandboxed-gates.sh` row of the shipped-scripts table — "Only the run driver issues `--stop`, on a PAUSE during its wait".

**Problem.** The header records a residual that does not hold. The checks that back it are below.

- **The session can issue the form unsandboxed.** The main checkout's launcher is a `runsUnsandboxed` row (`cli/src/generators/outerLoopScripts.ts` → the `launch-sandboxed-gates.sh` row). `cli/src/generators/sandboxProfile.ts` → `expectedSandbox` renders it as the `sandbox.excludedCommands` entry `bash <path>:*`, which matches any arguments. So a session can issue `bash <MAIN_REPO>/<scripts_dir>/launch-sandboxed-gates.sh --stop <target> <label>`, and it runs outside the session's sandbox. Nothing in the profile limits the form to the run driver. "No session issues it" is an instruction to sessions, not a property of the script.
- **The target is not tied to the caller.** `--stop` runs `lsg_target_check`, which is `hr_run_target_check_var` (`cli/templates/scripts/lib/harness-run-lib.sh`). Its clone arm, `hr_clone_target_check_var`, accepts any `<target>` that meets its conditions 1–5. Condition 1 needs only that the registry records a `clone` for the target's checked-out branch with that `worktree`. Condition 2 needs only that `<target>` is `hr_worktree_dir <main> <branch>`. No condition compares the target with the caller's own run copy, and an unsandboxed script cannot identify the caller.
- **The label and path are easy to find.** Labels are `<gate_key>_round_<j>`, such as `task_round_1`. A run copy's path is `<work_root>/<projectName>-<sanitized branch>`.

So a session of run A can stop the in-flight gate round of a concurrent run B. It does that by issuing `--stop <run copy B> task_round_<j>`. `lsg_stop` finds B's supervisor in the process table and sends `TERM` to its process group. B's sandboxed worker dies with its PID namespace.

- **If B's driver is waiting:** it reads `no run in flight` once the heartbeat is stale. It relaunches once (`host/gate_round.py` → `run_gate_round`, `RELAUNCH_LINE`). A second stop raises `GateRoundError` and parks B at `gates`.
- **If B's engine session is waiting in G.1:** its `--wait` refuses with no run in flight, which takes G.1's no-verdict-line `<escalate>`.

Two other statements make the same claim: the header's `Used by:` line, "by the run driver alone", and `docs/watcher.md`, "Only the run driver issues `--stop`". Anyone judging the form's exposure from these statements would bound it to one branch. The real reach is every concurrent run on the machine.

This finding corrects the record only. Whether to close the exposure is a design decision, so it is raised separately as a question in this review's return.

**Fix:**

1. In `cli/templates/scripts/launch-sandboxed-gates.sh`, in the header's `Used by:` lines, replace "its `--stop` form, by the run driver alone (STOP, AND WHO ISSUES IT)." with "its `--stop` form, by the run driver (STOP, AND WHO ISSUES IT)."
2. In the same file's `STOP, AND WHO ISSUES IT` paragraph, replace "; no session issues it." with: "; no flow instruction has a session issue it, but nothing structural stops one: the `sandbox.excludedCommands` entry for this file, `bash <path>:*`, admits `--stop` with any arguments."
3. In the same paragraph, replace the line pair "# Residual: a session that issues the main checkout's `--stop` stops only its own branch's round." with:
   ```
   # Residual: a session that issues the main checkout's `--stop` runs it
   # unsandboxed, and check 6 accepts any run copy the run registry records —
   # nothing ties <target> to the caller — so it can stop the in-flight round
   # of another concurrent run as well as its own. The stopped run's driver
   # relaunches once and parks at `gates` on a second stop; a stopped engine
   # session's `--wait` refuses with no run in flight.
   ```
4. In `docs/watcher.md`, in the `launch-sandboxed-gates.sh` row of the shipped-scripts table, replace "Only the run driver issues `--stop`, on a PAUSE during its wait" with "Only the run driver is instructed to issue `--stop`, on a PAUSE during its wait; a session can issue it too, for any run copy the registry records (the script's `STOP, AND WHO ISSUES IT` → its residual)".

No test asserts these sentences, so the fix runs no suite. The full suite runs later, in the Run gates phase.
