### Task 7 — Move the provisioning fixture suites onto the workspace layout

**Goal:** Every suite that stands in for `init`'s shipped Python tree, for provisioning and the bootstrap, plants the workspace layout through one helper. Every such suite that asserts the sync argv or the no-flow-host refusal asserts the new ones. No suite imports `FLOW_HOST_PROJECT`, which no longer exists. The rule this applies: when a check moves to reading a file one producer writes, the same change makes every path that stands in for that producer write it too (`harness-runs/lessons.md` → `## Evidence and measurement`, the fixture-helper lesson).

**Depends on:**

- **Task 5.** `cli/src/flowHost/layout.ts` exports `FLOW_HOST_WORKSPACE_FILES` = `['pyproject.toml', 'uv.lock']`, shipped at `<scriptsDir>/python/` beside `<pkg>/pyproject.toml` and `<pkg>/src/` for each `FLOW_HOST_PACKAGES` name. A member ships no `uv.lock`. `FLOW_HOST_PROJECT` and `flowHostProjectDir` are removed, so the suites below fail to load until this task moves them.
- **Task 6.** `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_flow_host_provision <src_scripts> <env_scripts>`, with `<ws>` = `<src_scripts>/python`, now:
  - refuses `flow-host: provision: failed — no flow host workspace at <ws> (no <file>); run npx devscene init --upgrade` when `<ws>/pyproject.toml` or `<ws>/uv.lock` is absent;
  - refuses `flow-host: provision: failed — no flow host package <pkg> at <ws>/<pkg>; run npx devscene init --upgrade` for a missing member manifest;
  - then runs `uv lock --check --offline --project <ws>`;
  - then runs `UV_PROJECT_ENVIRONMENT=<env_scripts>/python/.venv uv sync --frozen --all-packages --no-dev --no-editable --project <ws>`.

  The same task changed `hr_flow_host_exec <scripts_abs> <script> [args…]`, with `<py>` = `<scripts_abs>/python`. It now execs `uv run --frozen --no-sync --no-cache --project <py> <script> <args…>` (formerly `--project <py>/devscene-flow-host`), with `UV_PROJECT_ENVIRONMENT=<py>/.venv` and `PYTHONPATH` set to one `<py>/<pkg>/src` per name of `HR_FLOW_HOST_PACKAGES` (= `FLOW_HOST_PACKAGES`, `graphscene devscene-flow-host`), joined by `:` in list order, so `graphscene/src` comes first. And `hr_flow_host_missing <scripts_dir> <script>` now also refuses, before the marker check, when a `<scripts_dir>/python/<file>` of `HR_FLOW_HOST_WORKSPACE_FILES` is absent: it prints `no flow host workspace at <scripts_dir>/python (no <file>)` and returns **`2`**, where every other cause returns `1`. On status `2`, `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_ready` sets the off reason `the flow host cannot run devscene-run-driver (no flow host workspace at <scripts_dir>/python (no <file>)): run npx devscene init --upgrade`, never naming `flow-host-provision.sh`, which refuses that state. On status `1` the reason is unchanged.

**Where this layer stops.** Tests only. No behaviour under `cli/src` or `cli/templates` changes here, and `layout.ts` is Task 5's file. These suites are not this task's: `cli/test/flow-host-provision.test.mjs` (Task 6's), and `cli/test/doctor-flow-host.test.mjs` and `cli/test/flow-host-protection.test.mjs` (Task 8's). Task 8 may plant through the helper this task adds.

### Targets

- `cli/test/helpers/fixture.mjs` — one new export, `plantFlowHostWorkspace`.
- `cli/test/setup-worktree-flow-host.test.mjs`, `cli/test/init-provision-python.test.mjs`.
- `cli/test/create-worktree.test.mjs`, `cli/test/setup-worktree-checkout-sparse.test.mjs`, `cli/test/setup-worktree-clone-target.test.mjs`.
- `cli/test/watcher-planning-driver.test.mjs` — `expectedUvArgv`, `expectedUvEnv` and one new incomplete-workspace case.

**Work:**

- [ ] `helpers/fixture.mjs`: export `plantFlowHostWorkspace(scriptsDirAbs, { content } = {})`.
  - It writes `<scriptsDirAbs>/<FLOW_HOST_DIRNAME>/<file>` for each `FLOW_HOST_WORKSPACE_FILES` entry, and `<…>/<pkg>/pyproject.toml` for each `FLOW_HOST_PACKAGES` name, each holding `content` (default empty). It creates the directories and returns the workspace directory.
  - Every name comes from the compiled `dist/flowHost/layout.js` exports and none is retyped.
  - Document it as the one way a suite plants the tree `hr_flow_host_provision` checks.
- [ ] `setup-worktree-flow-host.test.mjs`:
  - Plant through the helper, replacing `projectOf` with the workspace directory.
  - Assert the two `uv` calls in order, exactly as stated above. For a `--target` run, both use the main checkout's workspace, with the environment in the clone.
  - Change the *"no flow host"* case to the `no flow host workspace … (no pyproject.toml)` line.
  - Where the stub `uv` keeps only its last call, make it append, so both calls are asserted.
  - Update the header's rule sentence from *"from its own `<scriptsDir>/python/devscene-flow-host`"* to the workspace.
- [ ] `init-provision-python.test.mjs`: change its expected argv, built today from `join(dir, INIT_SCRIPTS_DIR, 'python', 'devscene-flow-host')`, to the two calls against `join(dir, INIT_SCRIPTS_DIR, FLOW_HOST_DIRNAME)`, appending stub output as above. `init` itself writes the workspace root from the staged tree, so this suite plants nothing.
- [ ] `create-worktree.test.mjs`, `setup-worktree-checkout-sparse.test.mjs` and `setup-worktree-clone-target.test.mjs`:
  - Replace each `join(…, FLOW_HOST_DIRNAME, FLOW_HOST_PROJECT)` project plant, and its import, with `plantFlowHostWorkspace`, committing the same set of paths the helper writes wherever the suite committed its plant.
  - Correct any header sentence that names `scripts/python/devscene-flow-host` as *the* flow-host project.
  - Change no assertion that is not about the planted tree.
- [ ] `watcher-planning-driver.test.mjs`: bring the driver launch's expectations to `hr_flow_host_exec`'s new contract, stated under **Depends on:**.
  - In `expectedUvArgv`, change the `--project` value from `join(py, 'devscene-flow-host')` to `py`, which is `join(f.scripts, FLOW_HOST_DIRNAME)`.
  - In `expectedUvEnv`, build `PYTHONPATH` as `FLOW_HOST_PACKAGES.map((pkg) => join(py, pkg, FLOW_HOST_SOURCE_DIRNAME)).join(':')`, in list order.
  - Import `FLOW_HOST_DIRNAME`, `FLOW_HOST_PACKAGES` and `FLOW_HOST_SOURCE_DIRNAME` from `../dist/flowHost/layout.js` rather than retyping any name.
  - Plant nothing: the fixture's `<scriptsDir>/python/` is the tree `init` writes, the workspace root files included, so `hr_flow_host_missing`'s new check passes. Change no other assertion.
  - Add one case beside *"…the off line"* cases: key on, `pilotFixture` with the driver script planted, then remove `<f.scripts>/python/pyproject.toml`. Assert one engine session with no clause, and exactly one `planning driver off for '<BRANCH>': ` line containing `the flow host cannot run devscene-run-driver (no flow host workspace at <py> (no pyproject.toml)): run npx devscene init --upgrade`, with `<py>` = `join(f.scripts, FLOW_HOST_DIRNAME)` as the watcher resolves it. The line does not contain `flow-host-provision.sh`. Take `devscene-run-driver` from the suite's existing `DRIVER` constant.

**Verification:**

- Each edited suite passes, run one at a time as `npm test --workspace cli -- test/<name>.test.mjs`: `setup-worktree-flow-host`, `init-provision-python`, `create-worktree`, `setup-worktree-checkout-sparse`, `setup-worktree-clone-target`, `watcher-planning-driver`.
- `git grep -n -E 'FLOW_HOST_PROJECT|flowHostProjectDir' -- cli/test` finds nothing outside `doctor-flow-host.test.mjs` and `flow-host-protection.test.mjs`, which are Task 8's, and `flow-walker-hand-off.test.mjs`'s unrelated `DEVSCENE_FLOW_HOST_PROJECT` environment key.
