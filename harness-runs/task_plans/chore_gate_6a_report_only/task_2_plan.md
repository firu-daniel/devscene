### Task 2 — Test the REPORT line form and run-gates.sh's report-only helper

**Goal:** Pin, in the `cli` suite, the two things Task 1 changed: the byte-exact `REPORT` gate line that `gr_gate_line` prints, and the behaviour of `scripts/run-gates.sh` → `gate_report`. That behaviour is a `REPORT` line plus the indented output on a non-empty log, `unit_status` `ok`, nothing pushed onto `passed` or `failed`, and the unit named in `reported_list`. Also correct one test header that says gate 6a fails.

**Depends on:** Task 1, which produces these, named exactly so:
- `gr_gate_line REPORT <name> <secs> <detail>` printing `  REPORT <name> — <detail> (<secs> s)\n`;
- `gate_report <name> <command…>` in `scripts/run-gates.sh`, defined as a top-level `gate_report() {` … `}` block. It reads the global `log` and the arrays `passed` and `failed`, appends `"<name> (<n> line(s))"` to the scalar `reported_list` (joined with `, `), and on a non-empty log prints the detail `printed <n> line(s); report-only, never fails the round` and then each log line prefixed with eight spaces;
- the 6a arm `gate_report "6a no machine paths" bash scripts/check-machine-paths.sh`.

This task changes none of those files.

**Story-wide constraints this task acts on.**
- **No fixture inside this checkout.** Every case builds its directory under `os.tmpdir()` and removes it in process (`.claude/context/conventions.md` → `## The testing bar`). Reading `scripts/run-gates.sh` and the two libraries as read-only input is allowed.
- **Bash 3.2 floor.** Run the driver with `runBash` from `cli/test/helpers/fixture.mjs`, which `cli/test/gate-round-lib.test.mjs` already uses, so the helper is exercised under the same interpreter as that suite.
- **No mocking framework** in the `cli` suite. The substitutes are a bash driver and a stub command.

### Targets

- `cli/test/gate-round-lib.test.mjs` — the `REPORT` line form.
- `cli/test/run-gates-report-gate.test.mjs` (new) — `gate_report`'s behaviour and the 6a arm's call.
- `cli/test/no-container-home-paths.test.mjs` — its header comment only.

**Work:**

- [ ] `cli/test/gate-round-lib.test.mjs` → the case `gr_gate_line prints each line form byte-exact and nothing for another status`. Add `gr_gate_line REPORT "unit 6a" 1 "printed 2 line(s); report-only, never fails the round"` before the `pass` call, and add the expected `'  REPORT unit 6a — printed 2 line(s); report-only, never fails the round (1 s)\n'` at the same position. The `pass` status still prints nothing and returns `status=1`.
- [ ] `cli/test/run-gates-report-gate.test.mjs` (new). Open it with a header stating *"The rule this suite enforces: gate 6a's output is a report — a run-gates.sh unit graded by `gate_report` prints its output under a REPORT line and fails no round"*. The header also says the suite reads one fixed file, `scripts/run-gates.sh`, and is therefore not a tree guard. It also says what is deliberately not covered: running `run-gates.sh` whole, which only a Run gates round does.
  - **Driver setup.** Extract the `gate_report() {` … first column-0 `}` block from `scripts/run-gates.sh` text, and fail the case if it is not found. Write a driver under an `os.tmpdir()` directory. The driver opens with `set -uo pipefail`, as `scripts/run-gates.sh` does, and sources a copy of `scripts/lib/gate-round-lib.sh` (the helper calls only `gr_gate_line` from it), then sets `failed=(seed-fail)`, `passed=(seed-pass)`, `reported_list=""`, `unit_status=""`, `unit_secs=0` and `log=<dir>/log`. Then it defines the extracted function.
  - **Driver output.** The driver prints `failed=${#failed[@]} passed=${#passed[@]} status=$unit_status reported=$reported_list` after each call.
- [ ] Same file, cases:
  - **(a) A command printing two lines** (`printf 'a\nb\n'`). Stdout is the byte-exact `REPORT` line for that name, followed by `        a` and `        b`. The counts stay `failed=1 passed=1`, `status=ok`, and `reported` names the unit with `(2 line(s))`.
  - **(b) A silent command** (`true`). The output is an `ok` line, `passed=2`, and `reported` is unchanged.
  - **(c) Calling (a) twice.** The name appears in `reported` once.
  - **(d) The 6a arm.** The `6a)` arm of `scripts/run-gates.sh` contains `gate_report "6a no machine paths" bash scripts/check-machine-paths.sh`, and no line contains `gate_silent "6a`. This is a source assertion, the last-resort form `.claude/context/conventions.md` → `## The testing bar` permits. State why in the case: the arm is reachable only through a whole round.
- [ ] `cli/test/no-container-home-paths.test.mjs`: change only the header's *"gate 6a fails on any spelling of it"* to say that gate 6a reports any spelling of it. Leave the needle, the assertions and the rest of the header byte-identical.

**Verification:**

- Run this task's three test files through the `cli` layer's single-file command: `cli/test/gate-round-lib.test.mjs`, `cli/test/run-gates-report-gate.test.mjs` and `cli/test/no-container-home-paths.test.mjs`. Each exits 0 with `# fail 0`.
- `cli/test/run-gates-report-gate.test.mjs` reads exactly one repository file as text, `scripts/run-gates.sh`, plus the library copy it executes. It is not a tree-reading test, so no `treeGuards` entry is owed and no registering task is named.
- Case (a) would fail against the pre-branch `gate_silent` behaviour: that would print `FAIL`, report `failed=2`, and leave `reported` empty.

**Deviations from plan:**
- **Evidence downgrade — case (a) against `gate_silent`.** Not executed: no mutation run was made (the Bash read of `plugin/instructions/probe_route.md` → `## The route` was refused in don't-ask mode, so the probe route could not be followed). The claim rests on reading: case (a) compares stdout byte-exact against a `REPORT` line and `failed=1 … reported=unit 6a (2 line(s))`, while `scripts/run-gates.sh` → `gate_silent` prints `  FAIL  … (printed output, which is the finding, N s)` and pushes onto `failed`, so both assertions would differ.
- **Assumption:** the driver normalises each line's trailing `(<secs> s)` to `(N s)` before the byte-exact comparison, because `SECONDS` can tick over during a call; every other byte is compared exactly. Reversible by pinning the value instead.
