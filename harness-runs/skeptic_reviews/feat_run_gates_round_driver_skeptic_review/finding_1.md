### 1. The launcher's header and `docs/watcher.md` describe a `--stop` form that Finding 2 removes, along with a residual that never held

**File:** `cli/templates/scripts/launch-sandboxed-gates.sh`, header comment only. The sites:

- the `Used by:` lines — "`--stop` form, by the run driver alone (STOP, AND WHO ISSUES IT).";
- the line "# `--stop` runs checks 1–3 and 6 — of check 6, the target check alone — and";
- the paragraph `STOP, AND WHO ISSUES IT`, with its residual "a session that issues the main checkout's `--stop` stops only its own branch's round.";
- the `Usage:` line "launch-sandboxed-gates.sh --stop <target> <label>";
- the `Exit map` entries `0` and `5`, its refusal clause "for `--stop`, an unreadable process table, …", and "Exits 3 and 4 never come from `--stop`.".

Also `docs/watcher.md` → the shipped-scripts table, row `launch-sandboxed-gates.sh` — "Its `--stop <target> <label>` form finds the round's supervisor …" and "Only the run driver issues `--stop`, on a PAUSE during its wait".

**Problem.** The residual was false as written. The main checkout's launcher is excluded from the sandbox as `bash <path>:*` (`cli/src/generators/sandboxProfile.ts` → `expectedSandbox`), and that entry admits `--stop` from any session. `hr_run_target_check_var` accepts any run copy the run registry records. So a session could end another concurrent run's round, not only its own branch's.

The user decided to close the exposure (`harness-runs/clarifications/feat_run_gates_round_driver/answer_1.md`, Q1 option (b)). Finding 2 moves ending a round on PAUSE into the run driver and removes the `--stop` form. Every statement listed above then describes a form the script no longer has. A maintainer reading the header or the watcher table would look in the launcher for the PAUSE behaviour and find nothing there.

**This file's earlier wording is withdrawn.** It documented the exposure as a known residual; do not apply it. The fix below describes a launcher with no stop form. The driver's PAUSE handling owns ending a round.

**Naming.** Nothing written here calls the PAUSE action "stop". Use "end the round on PAUSE", so the action is not confused with the per-run `<stateDir>/STOP` or the global `AUTONOMOUS_STOP` (answer Q1).

**Fix.** Apply after Finding 2, whose code change these sentences describe. Edit only the header comment of `cli/templates/scripts/launch-sandboxed-gates.sh`; Finding 2 owns its code.

1. **`Used by:` lines.** Replace "issued before the run form on every autonomous fork; its `--stop` form, by the run driver alone (STOP, AND WHO ISSUES IT)." with "issued before the run form on every autonomous fork; and the run driver's Run gates row (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py`), which launches through it and never asks it to end a round (ENDING A ROUND ON PAUSE)."
2. **The check-6 line.** Delete the two lines "# `--stop` runs checks 1–3 and 6 — of check 6, the target check alone — and" / "# nothing else of the launch path.".
3. **The `STOP, AND WHO ISSUES IT` paragraph.** Replace it, its residual included, with:
   ```
   # ENDING A ROUND ON PAUSE. This script has no form that ends a round. The
   # run driver ends one on a PAUSE during its wait, itself
   # (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` →
   # `_end_round_on_pause`). It finds the process whose `args` are exactly
   # `bash <this file's directory>/launch-sandboxed-gates.sh --supervise <target>
   # <label>`, <target> canonical, and whose PID is its process group's: the
   # group leader the launch form's `setsid` makes. It sends `TERM` to that
   # group, which runs the supervisor's trap (START, SUPERVISE, WAIT). That
   # `args` spelling is the driver's contract; keep the launch line's
   # `--supervise "$target" "$label"` as it is. The form is not offered here
   # because this file's `sandbox.excludedCommands` entry, `bash <path>:*`,
   # admits any arguments from any session, and nothing here can tie a target
   # to its caller. STOP and the kill switch leave a round running. A session
   # or driver failure leaves the detached round running, and G.0 on resume
   # reuses its verdict or waits on it.
   ```
4. **`Usage:`.** Delete the line "launch-sandboxed-gates.sh --stop <target> <label>        send TERM to the process group of <label>'s supervisor".
5. **`Exit map`.**
   - Change its heading to "Exit map (the launch form prints one stdout line, or nothing on a refusal):".
   - Delete entry `0` (both lines).
   - In entry `2`, delete "; for `--stop`, an unreadable process table, a supervisor that leads no process group, or a group still alive HR_TEST_RUN_STALE_SECONDS after `TERM`", ending the sentence at "or a run that did not start".
   - Delete entry `5` and the line "Exits 3 and 4 never come from `--stop`.".
6. **`docs/watcher.md`, the `launch-sandboxed-gates.sh` row.**
   - In the "what it does" cell, replace "Its `--stop <target> <label>` form finds the round's supervisor in the process table and sends `TERM` to its process group, printing `stopped` or `none` (the script's `STOP, AND WHO ISSUES IT`)" with "It has no form that ends a round: the run driver ends one on PAUSE itself (the script's `ENDING A ROUND ON PAUSE`)".
   - In the "used by" cell, delete ". Only the run driver issues `--stop`, on a PAUSE during its wait".

No test asserts these sentences, so this fix runs no suite. The full suite runs later, in the Run gates phase.

- **Deviations from plan:** Step 6 (`docs/watcher.md`) was not edited: it is outside the `cli` layer's path, and Finding 2's commit (`32808c84`) already rewrote that row with no `--stop` form. The "what it does" cell reads "It has no form that ends a round: on a PAUSE during its wait, the run driver ends the round's process group itself (`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round_on_pause`)". The "used by" cell no longer has the "Only the run driver issues `--stop`" sentence. It cites the driver's function, not the script's `ENDING A ROUND ON PAUSE` heading. Steps 1–5 were applied to the launcher header as written.
- **Deviations from plan (general layer):** Step 6 was applied to the row as Finding 2 left it, not as the finding quotes it, because the quoted `--stop` sentence and the "Only the run driver issues `--stop`" sentence were already gone. The "what it does" cell keeps its citation of the driver function and now also cites the script's `ENDING A ROUND ON PAUSE`: "(`devscene-flow-host/src/devscene_flow_host/host/gate_round.py` → `_end_round_on_pause`; the script's `ENDING A ROUND ON PAUSE`)". The "used by" cell needed no edit. No test asserts this row, so nothing was run for it. `bash scripts/typecheck.sh` was run and printed `PASS: typecheck`.
