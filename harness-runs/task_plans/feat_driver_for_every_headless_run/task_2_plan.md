### Task 2 — Give the main doctor suite's fixtures a built driver environment

**Goal:** `cli/test/doctor.test.mjs` passes both before and after `doctor` grades an unbuilt driver environment as a failure, because its fixtures hold a built one.

**Why now.** `runCli` sets `FLOW_HOST_PROVISION_PROBE_ENV` to `off`, so a fixture's `init` never builds `<scriptsDir>/python/.venv`. Today `doctor` answers that with a `WARN  flow-host` line and exit 0. **Task 4** turns it into a failure, which would put every `CLEAN_SUMMARY` assertion on the wrong side. This task changes no behaviour under `cli/src/`.

**What later tasks take from here.** Tasks 3 and 4 import this helper from `cli/test/helpers/fixture.mjs`, under exactly this name and shape:

```js
/** Plant the marker `uv` writes into every environment, so `doctor` reads the driver's environment as built. */
export function plantFlowHostEnvironment(dir)
```

It takes the root of a repository that already holds a `devscene.config.json`, is synchronous and returns nothing.

### Targets

- `cli/test/helpers/fixture.mjs`
- `cli/test/doctor.test.mjs`

**Work:**

- [ ] `fixture.mjs`: export `plantFlowHostEnvironment(dir)`. It creates the directory `flowHostEnvDir(config)` (`cli/src/flowHost/layout.ts`) and writes `ENV_MARKER_FILE` (`cli/src/flowHost/provision.ts`) in it with the content `home = /usr/bin\n`, both names imported from `dist/`. The body is the local `plantEnvironment` in `cli/test/doctor-flow-host.test.mjs`, which Task 4 replaces with this export. Read the configuration with `JSON.parse`, not `requireConfig`, so a fixture with a deliberately broken shape can still be planted.
- [ ] `doctor.test.mjs` → `wiredFixture`: call it after the successful `init`.
- [ ] `doctor.test.mjs`: call it after each other `init` whose case asserts exit status 0, `CLEAN_SUMMARY`, or an exact set or count of failing checks. Those that build their own fixture call `runCli(…, ['init', …])` directly instead of `wiredFixture`; the builder that runs `config set execution.target` then `init` is one. A `doctor` run from a linked worktree is graded on the main checkout, so plant there. Leave a case alone where its fixture has no usable configuration.
- [ ] Where a case names `flow-host` or counts warnings, update it for the check now passing. Loosen no assertion.

**Deviations from plan:**

- The plan names the builder that runs `config set execution.target` then `init` (`remoteFixture`) as one that builds its own fixture. It starts from `wiredFixture`, which already plants, and a re-run `init` leaves `<scriptsDir>/python/.venv` in place, so a second call there would do nothing and none was added. The same holds for every `init --force` and `init --upgrade-workflows` over a planted fixture. The two cases that move `scriptsDir` and run `init` again do plant again. Checked by running the suite with the unbuilt-environment `warn` in `cli/src/doctor/checks.ts` → `FLOW_HOST_CHECK` temporarily changed to `fail`: 297 tests, 285 pass, 0 fail, 12 skipped, the same counts as without the change. The change was reverted.
- The fixtures `writeRetrievalConfig` wires without `init` (`retrievalDoctorFixture`, `pythonDoctorFixture`) are not planted: no case over them asserts exit 0, `CLEAN_SUMMARY` or a count of failing checks, and they carry no shipped Python packages, so `flow-host` reports package drift first.
- No case needed updating for `flow-host` or a warning count.
- Evidence downgrade: 12 cases (the `daemon-path` ones and the `command-resolves` deploy case) were skipped in both runs with "this host has no service manager: … launchctl did not answer", so they did not execute here. That they run over a planted fixture rests on reading: every `init`-built fixture in the file comes from `wiredFixture` or from a builder that now plants.

**Verification:**

- `npm test --workspace cli -- test/doctor.test.mjs` passes, with the same number of cases as before the change.
- Every `CLEAN_SUMMARY` case runs over a planted fixture: read the call sites, since the check still only warns at this point and a missed one would pass here.
- The planted file is ignored by git: `<scriptsDir>/python/.venv` is under the managed `.gitignore` block, so no case that reads `git status` changes.
