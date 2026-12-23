### Task 3 — Run the round on the real `git` and gate 13j on 4 workers

**Goal:** At the start of a round, put the real `git` first on `PATH` when `git` resolves to Apple's `/usr/bin/git` shim, and say so when it cannot be found. Run gate 13j on 4 workers, with every failing test still named and its failure still shown in the round's log.

**Depends on:** Task 1. `bash scripts/python-service.sh --package devscene-flow-host test --workers 4` runs the suite on 4 workers. It exits `0` on a pass, `1` on a failure, and `3` when `uv`, the environment or `pytest-xdist` is missing.

**Where this task stops.** Task 4 writes the `cli` suites for the new library and for `python_gate`. Task 5 updates `docs/development.md`. `scripts/test.sh` and `scripts/run-test-suite.sh` start the round and are not changed.

**What was checked while planning**, on the maintainer's Mac inside a sandbox: `xcrun --find git` prints `/Applications/Xcode.app/Contents/Developer/usr/bin/git`. That binary, called through a symlink named `git` in another directory, reports the same version and the same `--exec-path` as the shim, and runs `git submodule`. With a wrong `DEVELOPER_DIR`, `xcrun` prints an error and exits `1`.

### Targets

- `scripts/lib/gate-git-lib.sh` (new)
- `scripts/run-gates.sh`

**Work:**

- [ ] **`scripts/lib/gate-git-lib.sh`: one function, `gg_use_real_git <link_dir>`, always returning 0.** It is sourced, sets no shell option, and runs under bash 3.2. Follow `scripts/lib/gate-round-lib.sh` for the header: who sources it, the rule it enforces (only `git` changes, and a failed lookup never stops a round), and a short way to reproduce it by hand.
  - **Not the shim:** when `uname -s` is not `Darwin`, or `command -v git` finds nothing, or what it finds is not the same file as `/usr/bin/git` (bash's `-ef`), change nothing, print nothing and do not call `xcrun`.
  - **The shim:** take the path `xcrun --find git` prints, with its stderr discarded. Accept it only when it is absolute, an executable regular file, and not the same file as `/usr/bin/git`. Create `<link_dir>` holding one symlink, `git`, to that path, and check that `<link_dir>/git --version` succeeds. Then export `PATH="<link_dir>:$PATH"`, run `hash -r`, and print `run-gates: git: using <path> instead of Apple's /usr/bin/git shim`. Never put the real binary's own directory on `PATH`: it also holds `python3`, `make`, `clang` and others.
  - **Not found:** on any failed step, remove the link and `<link_dir>` if they were created, leave `PATH` as it was, and print `run-gates: git: could not find the real git behind Apple's /usr/bin/git shim (<reason>); running with the shim, which can make the gates much slower`. `<reason>` says in a few words which step failed.
- [ ] **Call it before the round's first `git` call.** In `scripts/run-gates.sh`, move the creation of `tmp_dir` and its `EXIT` trap above the `git -C "$script_dir" rev-parse` that finds the repository root, source the new library, and call `gg_use_real_git "$tmp_dir/git-bin"` between them. Add `$tmp_dir/git-bin/git` and then `$tmp_dir/git-bin` to what the trap removes, keeping its rule: known files, then directories with `rmdir`, never a recursive removal.
- [ ] **Gate 13j.** Its arm becomes `python_gate "13j devscene-flow-host tests" noskip bash scripts/python-service.sh --package devscene-flow-host test --workers 4`. The gate's name stays the same, because the records and the closing lines carry it. No other gate 13 leg changes.
- [ ] **`python_gate`'s failure output.** The failure arm prints only the log's last 25 lines, so with several failures an earlier test loses its name. Before that tail, print from the `FAILURES` and `ERRORS` sections of a `pytest` log, indented by eight spaces as the tail is: each test's header line, then that test's `E ` lines and its `<path>:<line>: …` lines, at most 40 per test with one line saying when more were cut.
  - A section starts at a line matching `^=+ (FAILURES|ERRORS) =+$` and ends at the next `^=+ .* =+$` line.
  - A header matches `^_+ [^_ ].* _+$`. A long test name leaves a single underscore on each side, and the `_ _ _ _` lines inside a traceback must not match.
  - A log with no such section, such as a lint leg's, prints nothing extra. Print the same tail as today afterwards.
  - Also change the `BLOCKED` arm's detail to begin `uv is missing, or the synced Python environment is missing or out of date; run bash scripts/python-service.sh provision …`, leaving the rest of the line as it is.
- [ ] **Header of `scripts/run-gates.sh`.** State which `git` the round uses on each kind of host and what happens when the real one is not found. State that gate 13j runs on 4 workers, and extend the sentence on when a gate 13 leg is `BLOCKED` to an environment that lacks what the leg needs.

**Verification:**

- `commands.typecheck` passes. It parses both files under `/bin/bash`.
- Reading `scripts/run-gates.sh` top to bottom, no `git` call comes before `gg_use_real_git`, and the trap is set before the library can create anything.
- Every way out of `gg_use_real_git` either exports a `PATH` whose only new entry is `<link_dir>`, or leaves `PATH` exactly as it was.

**Deviations from plan:**

- **Assumption:** `gg_use_real_git` also takes the "not found" way out when `<link_dir>` is not absolute or has a colon in its path, since neither can work as a `PATH` entry. Reversible: two `case` arms.
- **Assumption:** `scripts/run-gates.sh` makes `tmp_dir` absolute when `TMPDIR` is relative, because `tmp_dir` is now created before the `cd` to the repository root. Reversible: one line.
