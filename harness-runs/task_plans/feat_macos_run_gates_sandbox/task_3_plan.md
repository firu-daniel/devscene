### Task 3 — Hold the launcher's host dispatch, Seatbelt profile and process group in its suite

**Goal:** Bring `cli/test/launch-sandboxed-gates.test.mjs` up to the launcher Task 2 ships. The suite covers the new host dispatch, the Seatbelt arm's answers, refusals and profile lines, and the supervisor leading its own process group where `setsid` is absent. It never applies a real sandbox.

**Depends on:** Task 2, which ships these contracts in `cli/templates/scripts/launch-sandboxed-gates.sh`. Restated so this task does not guess:
- **Host dispatch.** A base profile with `.sandbox.enabled` `false` answers `in-session`, exit 4, on every host. Otherwise `hr_gate_sandbox_probe_var` (Task 1) sets `HR_GATE_SANDBOX`. `bwrap` takes today's arm. `seatbelt` takes the new arm. `none` refuses with exit 2 and one stderr line beginning `launch-sandboxed-gates.sh: this host has neither bubblewrap nor Seatbelt`.
- **The Seatbelt binary and preflight.** `sandbox-exec` resolves from `PATH`; when absent, the refusal begins `launch-sandboxed-gates.sh: sandbox-exec is not on PATH`. The preflight is `sandbox-exec -p '(version 1)(allow default)' /usr/bin/true`; when it fails, the refusal quotes its first stderr line after `sandbox-exec cannot start a sandbox here: `.
- **The supervisor's command.** `sandbox-exec -p <profile> env -u <each base envVars name> -u RUN_TEST_SUITE_WORKER TMPDIR=<private dir> bash <target>/<scripts_dir>/run-test-suite.sh --no-detach <label>`, run from the target, with the private directory removed on every supervisor exit, `TERM` included (exit 143).
- **The profile.** One rule per line, in the order Task 2's header paragraph THE SEATBELT PROFILE lists. The path-carrying lines are exactly:
  - `(allow file-write* (subpath "<target>"))` and `(allow file-write* (subpath "<tmpdir>"))`;
  - `(deny file-write* (subpath "<c>"))` for each exact `denyWrite` entry under the target, in the profile's order;
  - the same form for `.bash_profile`, `.bashrc`, `.gitconfig`, `.gitmodules`, `.idea`, `.profile`, `.ripgreprc`, `.vscode`, `.zprofile`, `.zshrc`, then `.claude`, then `.git`, each under the target;
  - `(deny file-read* (subpath "<p>"))` for each existing base-profile credential path, then its canonical form where that differs.

  The network lines are exactly `(deny network*)`, `(allow network* (local ip "localhost:*"))` and `(allow network* (remote ip "localhost:*"))`. A path carrying `"` refuses with `cannot express '<p>' in the gate's Seatbelt profile`.
- **The process group.** On every host the supervisor's PID is its PGID, and its `args` are exactly `bash <scripts>/launch-sandboxed-gates.sh --supervise <target> <label>`.

**Where this task stops.** This task changes no launcher or library code. A case that fails against Task 2's behaviour is a defect in Task 2's file, to be raised, never papered over by loosening an assertion. Whether a real Seatbelt profile holds is not a suite's to show: `docs/sandbox-verification.md` §11 (Task 6) owes those rows by hand.

**Story-wide constraints this task acts on.** No case reaches the network, starts a session, or runs the real `bwrap` or `sandbox-exec`. Stubs come first on `PATH`, and a case that needs a binary absent hides it with `pathHiding` (F12). No fixture is created inside this checkout (`.claude/context/conventions.md` → `## The testing bar`). Assert on what reached the disk, never on an exit status alone (`harness-runs/lessons.md` → *Evidence and measurement*).

### Targets

- `cli/test/launch-sandboxed-gates.test.mjs` — the seam, the `sandbox-exec` stub, and the new and re-specified cases.

**Work:**

- [ ] **The seam and the stub.** Redefine `hr_gate_sandbox_probe_var` at the end of the fixture's installed library, in place of today's `hr_placeholder_host_probe_var` override. `launcherFixture` takes `arm: 'bwrap' | 'seatbelt' | 'none'` (default `bwrap`) in place of `host`, plus a `probe: false` option that leaves the real probe in place. Add a `SANDBOX_EXEC_STUB` beside `BWRAP_STUB`. Its preflight form (no command after `-p <profile>` but `/usr/bin/true`) answers `STUB_SBX_PREFLIGHT_RC`, with `STUB_SBX_PREFLIGHT_ERR` on stderr. Otherwise it writes the profile argument to `$STUB_OUT/sbx-profile.txt`, its argv to `$STUB_RECORD`, and `$PPID` (the supervisor) to `$STUB_OUT/supervisor-pid`. It then runs the words after the profile with `STUB_IN_SBX=1`, defers `TERM` until they return, and exits 143 after one. The gate stub also records `TMPDIR` and whether `STUB_IN_SBX` was set. Rewrite the header's rule to name both arms, and add to its *Not covered* paragraph that no case applies a real Seatbelt profile, with `docs/sandbox-verification.md` §11 owing those rows.
- [ ] **Host dispatch cases.** (a) becomes: arm `none` refuses, exit 2, one stderr line with the literal opening above, nothing on stdout, and neither stub called. (b) becomes: the base profile's sandbox off answers `in-session`, exit 4, under each of `bwrap`, `seatbelt` and `none`, with no stub called. Cases (c)–(v) keep arm `bwrap` and their assertions. A new case runs with `probe: false` and a `uname` stub answering `Darwin`: the real probe takes the Seatbelt arm, and the `sandbox-exec` stub records a run.
- [ ] **The Seatbelt arm's run.** A started run is `pending`, exit 3, and `run-test-suite.sh --wait` collects its verdict. The gate stub records that it ran under the stub, with `RUN_TEST_SUITE_WORKER` and every base-profile `envVars` name unset. Its `TMPDIR` is a directory outside the target that no longer exists once the supervisor has exited. Compare every path-carrying line of `sbx-profile.txt`, in order, against a list built here from the fixture's profiles with `jq`. Assert the three network lines verbatim, and assert no other line opening `(allow network`. `snapshotTree` shows nothing under the fixture changed but the lane files.
- [ ] **The Seatbelt arm's refusals.** With `sandbox-exec` hidden, the refusal carries the literal opening above and nothing is recorded. A failing preflight refusal quotes `STUB_SBX_PREFLIGHT_ERR`. A `denyWrite` entry under the target whose leaf carries `"` refuses with `cannot express` and records no run past the preflight. A registered clone takes its protected paths from the recorded per-run profile, in a case mirroring (k).
- [ ] **The process group, and ending a round.** Hide `setsid` on each arm in turn. Hold the gate (`STUB_GATE_HOLD`) and read the supervisor's PID from `supervisor-pid` (the Seatbelt stub) or from a `$PPID` record the `bwrap` stub writes the same way. `process.kill(-pid, 0)` must succeed, proving the supervisor leads its group. Then `process.kill(-pid, 'SIGTERM')`. The supervisor's group is gone within the case's bound. On the Seatbelt arm its private `TMPDIR` is removed. On the `bwrap` arm its placeholders are swept.

**Verification:**

- `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` passes, every case reading its expected values from the contract restated above or from the fixture's own profiles, never from the launcher's output.
- No case runs a real sandbox: grep the file and find every `bwrap` and `sandbox-exec` reached through a stub on `PATH`, with each absence made by `pathHiding`.
- The process-group case fails against a launcher whose no-`setsid` branch does not make the supervisor lead its group. Check this by reading: the assertion is `process.kill(-pid, 0)` on the supervisor's own PID, never on the stub's.
