### Task 5 — Document which `git` the gates use and gate 13j's workers

**Goal:** Make `docs/development.md` → `## 5. Verifying a change` say which `git` a round uses and that gate 13j runs on 4 workers, and correct the sentences this branch makes incomplete.

**Depends on:** Tasks 1 and 3. The behaviour to describe:

- `scripts/run-gates.sh` calls `gg_use_real_git` (`scripts/lib/gate-git-lib.sh`) before its first `git` call. On a Mac where `git` resolves to Apple's `/usr/bin/git` shim, it finds the real binary with `xcrun --find git` and puts a directory holding only a link to it first on `PATH`, so every other tool resolves as before. It prints which `git` it uses. When it cannot find the real one, it says so and runs with the shim. On any other host, Linux included, it changes and prints nothing.
- Gate 13j runs `bash scripts/python-service.sh --package devscene-flow-host test --workers 4`, which needs `pytest-xdist` in the package's environment. Without it the wrapper exits `3` and the leg is `BLOCKED`. The other packages' tests run serially.
- When a Python test leg fails, the round prints each failing test's name and its error lines before the last 25 lines of the log.

### Targets

- `docs/development.md`

**Work:**

- [ ] **The paragraph opening "Nine of the sixteen run unattended".** Add which `git` the round uses, as above, and why: inside a round the shim often starts `xcodebuild -license check` on each call. Name the one exception: the case *"an empty inherited PATH still reaches the tools the run needs"* in `cli/test/outer-loop-scripts.test.mjs` gives the watcher an empty `PATH` on purpose, so on a Mac its few `git` calls still use the shim. Extend the sentence on a `BLOCKED` gate 13 leg to an environment that is out of date.
- [ ] **Gate 13, leg 13j.** Give the new command and say it runs on 4 workers and runs the same tests as the serial command, `bash scripts/python-service.sh --package devscene-flow-host test`, which still works. Add the failure output described above.
- [ ] **Gate 13, "A leg is `BLOCKED`, not failed".** Add the third cause: an environment without `pytest-xdist`, for 13j only, such as a checkout provisioned before this change. The remedy is the same `provision` command.
- [ ] **Gate 13, the re-lock.** A change to a member's `dev` dependency group re-locks the workspace too, not only one to `[project] dependencies`. After the re-lock command, "`13j` fails until it is done" holds for a runtime dependency. For a `dev` tool the lock does not carry, no provisioning installs it.

**Verification:**

- Every command in the changed text matches `scripts/run-gates.sh` and `scripts/python-service.sh` as they stand on the branch.
- No duration or speed-up is stated anywhere in the change: the maintainer measures those by hand after the merge.
- `git grep -nE '13j|13h–13j' -- docs/development.md` shows no sentence that still describes 13j as the serial command.
