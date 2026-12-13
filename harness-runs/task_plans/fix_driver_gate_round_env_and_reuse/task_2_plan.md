### Task 2 — Prove the reuse and the kept log through the launcher, and describe the lane

**Goal:** Show on both sandbox arms that `launch-sandboxed-gates.sh` answers a finished verdict after a state-directory commit without running a gate, and runs again after a change outside it while the earlier run stays readable. Bring the other descriptions of the lane and the reuse under `cli/` in line.

**Depends on:** Task 1, which changes `run-test-suite.sh`. The launcher runs `run-test-suite.sh --no-detach <label>` inside its sandbox, and after Task 1 that form:

- reuses a finished `<label>.verdict` while the tree outside the state directory is clean and `<label>.commit` and HEAD have the same content outside it, restamping `.verdict` and running no gate. It ignores the untracked device placeholders the `bwrap` arm mounts;
- otherwise first moves a finished earlier run to `<lane>/replaced/<label>.<n>.log`, `.verdict` and `.commit` (`<n>` from 1), then runs the gates. `<lane>` is `<state_dir>/test_run_logs/<sanitized branch>`.

**Where this layer stops.** The launcher needs no code change and gets none: it always starts its supervisor, and the reuse is decided inside the sandbox. `run-test-suite.sh` and its suite are Task 1's. The committed copy `harness-runs/test_run_logs/README.md` is Task 5's. The self-adopted copies under `scripts/` are re-rendered by the owner after merge.

### Targets

- `cli/test/launch-sandboxed-gates.test.mjs` — one case per arm, and the file header's rule.
- `cli/templates/scripts/lib/harness-run-lib.sh` — the comment paragraph `THE RUN GATES LANE` only.
- `cli/templates/state-dir/test_run_logs/README.md` — the lane's contract file.
- `cli/templates/scripts/README.md` — the `run-test-suite.sh` clause of the paragraph opening *"The other family in this directory is not generated"*.

**Work:**

- [ ] `launch-sandboxed-gates.test.mjs`: for each arm (`bwrap`, `seatbelt`), one case over `launcherFixture`.
  1. Launch with `STUB_EXIT: '1'` and collect the `fail` line. Wait for `f.exited` and, on the `bwrap` arm, for the placeholders' sweep. Assert `<label>.commit` names HEAD; on the `bwrap` arm this is what shows the mounted placeholders did not read as a dirty tree.
  2. Commit one new file under the state directory. Launch again: the answer is `pending` with exit 3, `--wait` collects the same `fail` line, and `gateRuns()` still holds one run.
  3. Commit one new file outside the state directory. Back-date `.verdict` before launching, because the launcher's `started()` compares whole seconds and a verdict restamped in the same second would read as the new run's. Launch with the gate passing: `--wait` collects `pass`, `gateRuns()` holds two runs, and `replaced/<label>.1.log` and `.1.verdict` hold the first run's bytes.
- [ ] Wait for the stub's exit marker, and for the sweep where there is one, after each launch. The marker persists between launches, so remove it before the next one. Add the rule to the file header in one sentence.
- [ ] `harness-run-lib.sh` → `THE RUN GATES LANE`: name `replaced/<label>.<n>.{log,verdict,commit}` beside the lane files, as `run-test-suite.sh`'s alone to write and no reader's to list. Comment lines only.
- [ ] `test_run_logs/README.md`: in the paragraph opening *"A log appears on each gate run"*, replace the sentences that say a re-run truncates the log and that a run is reused only on the same commit. A re-run of a label collects the finished verdict while nothing outside the state directory has changed since, commits to the state directory included. Otherwise the finished run's log, verdict and commit move to `<branch>/replaced/<label>.<n>.*` before the new run starts, and a kept `fail` line still names the live log's path. Keep *"Nothing rotates or archives the directory"* true by saying that nothing removes a replaced run. In the first paragraph, name `replaced/` beside the other files. In `cli/templates/scripts/README.md`, change *"when that run finished on the commit the checkout is at, with nothing changed since"* to *"when that run finished and nothing outside the state directory has changed since"*.

**Verification:**

- `npm test --workspace cli -- test/launch-sandboxed-gates.test.mjs` passes. Read the counts and the exit status.
- `git diff -U0 -- cli/templates/scripts/lib/harness-run-lib.sh` shows changed lines that all begin with `#`.
- `git grep -nE "finished on the commit" -- 'cli/templates/*.md'` prints nothing.
- `git diff --stat` does not list `cli/templates/scripts/launch-sandboxed-gates.sh`.
