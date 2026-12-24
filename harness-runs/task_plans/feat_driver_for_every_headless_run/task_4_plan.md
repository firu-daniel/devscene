### Task 4 — Fail doctor on an unbuilt driver environment in every repository

**Goal:** `doctor`'s `flow-host` check fails on an environment that is not built, naming the command that builds it, whatever the configuration holds. Under `--remote-job` it still warns.

**Depends on:** Task 2, which exports `plantFlowHostEnvironment(dir)` from `cli/test/helpers/fixture.mjs` (synchronous; takes the root of a wired repository; writes the marker that makes the environment read as built), and Task 3, which used it in every other suite that asserts `doctor`'s exit status.

**What this task leaves.** `scriptDrivenPlanningEnabled` in `cli/src/config/model.ts` loses its last caller here and is deleted by **Task 8**. The line that names a leftover setting as removed belongs to the `config` check and is Task 8's too.

### Targets

- `cli/src/doctor/checks.ts`
- `cli/test/doctor-flow-host.test.mjs`

**Work:**

- [ ] `checks.ts` → `FLOW_HOST_CHECK`: drop the `scriptDrivenPlanningEnabled` branch and its import, and delete the closing `warn` for the setting off. After the `ctx.remoteJob` arm, which keeps its text and its grade, an unbuilt environment is always `fail`. Keep the shared `finding` text (the environment's path, the `uv` prerequisite, the command, *outside the sandbox*). End the failure with its reason: every headless run starts with the run driver, which runs from this checkout's environment, and until it is built a run goes to an engine session instead.
- [ ] Rewrite the check's doc comment to match: package drift warns, an unbuilt environment fails, and it warns under `--remote-job` because the job builds the environment after its preflight. Package drift, the linked-package remedy and the `pass` line do not change.
- [ ] `doctor-flow-host.test.mjs`: replace the local `plantEnvironment` with the shared helper, and delete `enableScriptDrivenPlanning`. The case that expected a warning and the case that expected a failure with the setting on become one: on a freshly wired repository `doctor` exits 1 with a `FAIL  flow-host` line naming the command and *outside the sandbox*, then passes once planted. The `--remote-job` case keeps its warning, with no setting written.
- [ ] In the same suite, the case with no `uv` reachable now expects a `FAIL  flow-host` line carrying *install uv first*. The three `uv` cases that call the `doctor` helper, which asserts exit 0, need a planted environment. Rewrite the suite's header rule without the setting.

**Verification:**

- `npm test --workspace cli -- test/doctor-flow-host.test.mjs` passes.
- One case writes `execution.scriptDrivenPlanning: false` into the fixture's configuration and still gets the `FAIL  flow-host` line, so the value is shown to change nothing.
- `git grep -n "scriptDrivenPlanning" -- cli/src/doctor` prints nothing.
