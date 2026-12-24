### Task 3 — Pin the wrapper's `git` and gate 13j's 5 workers

**Goal:** The `cli` suites hold the new behaviour of `scripts/python-service.sh`, the split library and gate 13j's command.

**Depends on:** Task 1 and Task 2, which wrote what these suites pin.

- **`scripts/lib/gate-git-lib.sh`** (Task 1):
  - `gg_git_is_shim` returns 0 only when `uname -s` prints `Darwin` and `command -v git` is the same file as `/usr/bin/git`, else 1. It never calls `xcrun`.
  - `gg_link_real_git <link_dir>` prints nothing and always returns 0. On success `<link_dir>`, holding only a `git` link, is first on `PATH` and `GG_REAL_GIT` is the real path. On failure `PATH` is unchanged, `<link_dir>` is absent and `GG_GIT_REASON` is the reason. The other variable is empty, and both are when `git` is not the shim.
  - `gg_use_real_git <link_dir>` prints the same lines as before.
- **`scripts/python-service.sh`** (Task 1), where `git` is the shim:
  - It creates `$TMPDIR/devscene-python-git.XXXXXX/git-bin/git`, puts that `git-bin` first on `PATH` before its own first `git` call, and removes the directory when it exits.
  - It prints nothing about `git` on success. On failure it prints one stderr line starting `python-service: git: could not find the real git behind Apple's /usr/bin/git shim (`, and the command runs with the same exit status.
  - On any other host, or with no `lib/gate-git-lib.sh` beside it, it creates nothing and prints nothing about `git`.
- **`scripts/run-gates.sh`** (Task 2): the `13j)` arm calls `bash scripts/python-service.sh --package devscene-flow-host test --workers 5`.

### Targets

- `cli/test/gate-git-lib.test.mjs`
- `cli/test/python-service.test.mjs`
- `cli/test/run-gates-python-gate.test.mjs`

Each suite reads fixed files only, so none is a tree guard and none needs a `treeGuards` entry. Remove no existing case and weaken no existing assertion.

**Work:**

- [ ] **`gate-git-lib.test.mjs`.** Keep every existing case unchanged: they prove that the round's lines did not move. Add cases for `gg_git_is_shim` (shim, `Linux`, another `git` first) and for `gg_link_real_git` (one success, one failed lookup, one host without the shim), asserting empty output, the two variables, `PATH` and `<link_dir>`. Update the header.
- [ ] **`python-service.test.mjs`: a shim fixture.** Extend `buildFixture` with an option that copies `scripts/lib/gate-git-lib.sh` beside the script, leaves out the `gitBin` link so that `git` is `/usr/bin/git`, points `TMPDIR` at a fixture directory, and puts `uname` and `xcrun` stubs first on `PATH`.
  - The `xcrun` stub logs its call and names a stub `git` that logs its arguments and then runs `runnerGit()` with them.
  - The `uv` stub also records `command -v git` and what that directory holds, in a separate log, so `assertCalls` stays as it is.
  - Skip the shim cases where the host has no `/usr/bin/git`, and say so in the header.
- [ ] **`python-service.test.mjs`: the shim replaced.** Drive `lint`, `test`, `run`, `probe` and `check`. Assert:
  - each `uv` call saw the link, alone in its directory;
  - the script's own `git rev-parse` went through the stub `git`;
  - `uv` resolves as before, stdout is what it is without the shim, and stderr has no `git` line;
  - a failing `test` still exits `1`, and a probe exiting `7` still exits `7`;
  - no `devscene-python-git.*` entry is left in `TMPDIR`. Do not assert that `TMPDIR` is empty, because Apple's tools may write there;
  - `container-test` with a stub `docker` whose `up` fails exits `1`, still calls `down -v`, and leaves no such entry. Correct the header line that says only the no-`docker` exit is pinned.
- [ ] **`python-service.test.mjs`: nothing replaced.** With `uname` printing `Linux`, and with another `git` first on `PATH` as inside a round: `xcrun` is never called, `uv` sees the same `git` as before, and no directory is created. With `xcrun` exiting `1`: `uv` sees `/usr/bin/git`, exactly one stderr line about `git` is printed, statuses `0`, `1` and a probe's `7` are unchanged, and no directory is left.
- [ ] **`run-gates-python-gate.test.mjs`.** Change the 13j case's title and its expected command to 5 workers. Leave the rest of the file as it is: `4 workers` in `PYTEST_LOG` is sample input, not the gate's setting.

**Verification:**

- `npm test --workspace cli -- test/gate-git-lib.test.mjs` passes.
- `npm test --workspace cli -- test/python-service.test.mjs` passes.
- `npm test --workspace cli -- test/run-gates-python-gate.test.mjs` passes.
- Each header still states the rule its file enforces and what it leaves uncovered: Apple's real shim, the real `xcrun` and a whole round.
