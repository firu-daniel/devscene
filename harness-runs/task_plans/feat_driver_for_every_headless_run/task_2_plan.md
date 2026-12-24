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

**Verification:**

- `npm test --workspace cli -- test/doctor.test.mjs` passes, with the same number of cases as before the change.
- Every `CLEAN_SUMMARY` case runs over a planted fixture: read the call sites, since the check still only warns at this point and a missed one would pass here.
- The planted file is ignored by git: `<scriptsDir>/python/.venv` is under the managed `.gitignore` block, so no case that reads `git status` changes.
