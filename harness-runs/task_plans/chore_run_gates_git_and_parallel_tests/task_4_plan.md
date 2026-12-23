### Task 4 — Pin the round's `git` lookup and gate 13's failure output

**Goal:** Two `cli` suites: one for `scripts/lib/gate-git-lib.sh`, one for `python_gate` in `scripts/run-gates.sh`. Neither runs a round.

**Depends on:** Task 3, which wrote what these suites pin.

- **`gg_use_real_git <link_dir>`** always returns 0.
  - When `uname -s` is not `Darwin`, or `command -v git` is not the same file as `/usr/bin/git`, it changes nothing, prints nothing and does not call `xcrun`.
  - Otherwise it takes the path from `xcrun --find git`, links it as `<link_dir>/git`, checks `--version` through the link, puts `<link_dir>` first on `PATH`, and prints `run-gates: git: using <path> instead of Apple's /usr/bin/git shim`.
  - On any failure it leaves `PATH` as it was and no `<link_dir>` behind, and prints a line starting `run-gates: git: could not find the real git behind Apple's /usr/bin/git shim (`.
- **`python_gate <name> <skip4|noskip> <command…>`** grades exit `0` as `ok`, `3` as `BLOCKED` (on neither `passed` nor `failed`), and anything else as `FAIL`, except `4` with `skip4`. On `FAIL` it prints, indented by eight spaces, each test header from the `pytest` log's `FAILURES` and `ERRORS` sections, with that test's `E ` lines and `<path>:<line>: …` lines, at most 40 per test, and then the log's last 25 lines.
- **Gate 13j** calls `bash scripts/python-service.sh --package devscene-flow-host test --workers 4`.

### Targets

- `cli/test/gate-git-lib.test.mjs` (new)
- `cli/test/run-gates-python-gate.test.mjs` (new)

Each suite reads fixed files only, so neither is a tree guard and neither needs a `treeGuards` entry.

**Work:**

- [ ] **`gate-git-lib.test.mjs`, the shim replaced.** Source a copy of the library in one `bash` process whose `PATH` is a stub directory, then `/usr/bin:/bin`. The stubs are `uname` (prints `Darwin`), and `xcrun`, which logs its arguments and prints the path of a stub `git` in a directory whose name contains a space and which also holds a stub `python3`. This works on any host that has `/usr/bin/git`; skip these cases where it does not, and say so in the header. Assert that `command -v git` is `<link_dir>/git`, that a child `bash -c 'git --version'` prints the stub's output, that `<link_dir>` holds only `git`, that the printed line is exact, and that `command -v` answers the same before and after for `bash`, `sed`, `awk` and `python3`.
- [ ] **`gate-git-lib.test.mjs`, nothing changed.** With `uname` printing `Linux`, and separately with another `git` ahead of `/usr/bin` on `PATH`: `PATH` is byte-identical, nothing is printed and the `xcrun` stub was never called.
- [ ] **`gate-git-lib.test.mjs`, not found.** One case each for `xcrun` exiting `1`, printing `/usr/bin/git`, printing a path that does not exist, and printing a `git` that exits `1`. Each returns 0, leaves `PATH` byte-identical and `<link_dir>` absent, and prints the "could not find" line. Add one source assertion on `scripts/run-gates.sh`, with the reason written down (only a whole round reaches it): the call to `gg_use_real_git` comes before the first line that runs `git`.
- [ ] **`run-gates-python-gate.test.mjs`.** Extract the top-level `python_gate() {` … `}` block and drive it as `cli/test/run-gates-report-gate.test.mjs` drives `gate_report`, seeding `failed`, `passed`, `python_blocked`, `python_skip_reason`, `unit_status`, `unit_secs` and `log`. Feed it a command that prints a log the test holds as text and exits with a chosen status. The log is a parallel `pytest` run with two failures and one setup error, one header long enough to leave a single underscore on each side, `[gw1]` lines, a `_ _ _ _` line inside a traceback, and more than 25 lines after the first failure. Assert:
  - on exit `1`, all three test names and their `E ` lines are printed, the `_ _ _ _` line is not taken for a header, a test with more than 40 lines is cut with the notice, and the gate is on `failed`;
  - on exit `3`, the gate is `BLOCKED` and on neither `passed` nor `failed`;
  - on exit `1` with a log that has no `pytest` section, only the tail is printed.
- [ ] **Gate 13j's arm.** A source assertion on `scripts/run-gates.sh`, for the same written reason: the `13j)` arm passes exactly the command above to `python_gate`, and no other gate 13 arm contains `--workers`.

**Verification:**

- `npm test --workspace cli -- test/gate-git-lib.test.mjs` passes.
- `npm test --workspace cli -- test/run-gates-python-gate.test.mjs` passes.
- Each file's header states the rule it enforces and what it leaves uncovered: Apple's real shim, the real `xcrun`, and a whole round.
