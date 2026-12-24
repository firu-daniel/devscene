### Task 3 — Give the other suites that run doctor a built driver environment

**Goal:** every other suite that asserts `doctor`'s exit status, or its exact set of failing checks, runs over a fixture whose driver environment is built.

**Depends on:** Task 2, which exports `plantFlowHostEnvironment(dir)` from `cli/test/helpers/fixture.mjs`: synchronous, returns nothing, and takes the root of a repository that already holds a `devscene.config.json`. It writes the marker file that makes `doctor`'s `flow-host` check read the environment as built.

**Why.** A fixture's `init` builds no environment, because the test helpers switch the build off. `doctor` warns about that today; **Task 4** makes it a failure, and these suites would then see exit 1. This task changes no behaviour under `cli/src/`. `cli/test/doctor-flow-host.test.mjs` is Task 4's, and `cli/test/doctor.test.mjs` was Task 2's.

### Targets

- `cli/test/doctor-branch-protection.test.mjs`
- `cli/test/doctor-upgrade-drift.test.mjs`
- `cli/test/doctor-profile-sandbox.test.mjs`
- `cli/test/doctor-sandbox-prerequisites.test.mjs`
- `cli/test/doctor-main-anchor.test.mjs`
- `cli/test/scripts-dir.test.mjs`
- `cli/test/init.test.mjs`

**Work:**

- [ ] In the six suites other than `init.test.mjs`, call `plantFlowHostEnvironment(dir)` in the shared fixture builder, after its successful `init`. In `doctor-upgrade-drift.test.mjs` that is `wired`; its cases compare a tree snapshot taken before and after `doctor`, so plant before the first snapshot.
- [ ] `scripts-dir.test.mjs`: plant after `init` in each case that runs `doctor` through `runOk`. The directory follows the fixture's own `scriptsDir`, which the helper reads from its configuration. Plant before a snapshot the case later compares.
- [ ] `init.test.mjs`: plant before `doctor` in the two cases that depend on its result. One asserts `doctor.status` is 0 after the note about uncovered source directories. The other asserts that the failing checks are exactly `['remote']` in a repository `--git-init` created. The other `doctor` calls in that file read one check's line, so leave them.
- [ ] Where a suite asserts an exit status through a helper that returns `status`, check that each expected value still names the check under test and not the environment.

**Verification:**

- Each edited suite passes through its own single-file command, `npm test --workspace cli -- test/<name>.test.mjs`.
- `git grep -n "\['doctor'" -- cli/test` lists no other call whose case asserts exit 0 or an exact set of failures over an unplanted fixture. `config-sandbox`, `doctor-keep-awake`, `doctor-tree-guards`, `profile-local-protection`, `wrapper-root-placement`, `flow-host-protection` and `flows-protection` read one check's line, compare two runs, or expect exit 1, and need no edit.

**Deviations from plan:**

- **Evidence downgrade:** cases (b), (d), (e) and (f) of `cli/test/doctor-sandbox-prerequisites.test.mjs` skip on the macOS host this task ran on (`platform darwin is not a Linux/WSL2 host`). That they are unaffected rests on reading: each asserts only the `sandbox-prerequisites` line, never an exit status.
