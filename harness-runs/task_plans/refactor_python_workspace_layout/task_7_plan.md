### Task 7 — Move the provisioning fixture suites onto the workspace layout

**Goal:** Every suite that stands in for `init`'s shipped Python tree, for provisioning and the bootstrap, plants the workspace layout through one helper. Every such suite that asserts the sync argv or the no-flow-host refusal asserts the new ones. No suite imports `FLOW_HOST_PROJECT`, which no longer exists. The rule this applies: when a check moves to reading a file one producer writes, the same change makes every path that stands in for that producer write it too (`harness-runs/lessons.md` → `## Evidence and measurement`, the fixture-helper lesson).

**Depends on:**

- **Task 5.** `cli/src/flowHost/layout.ts` exports `FLOW_HOST_WORKSPACE_FILES` = `['pyproject.toml', 'uv.lock']`, shipped at `<scriptsDir>/python/` beside `<pkg>/pyproject.toml` and `<pkg>/src/` for each `FLOW_HOST_PACKAGES` name. A member ships no `uv.lock`. `FLOW_HOST_PROJECT` and `flowHostProjectDir` are removed, so the suites below fail to load until this task moves them.
- **Task 6.** `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_flow_host_provision <src_scripts> <env_scripts>`, with `<ws>` = `<src_scripts>/python`, now:
  - refuses `flow-host: provision: failed — no flow host workspace at <ws> (no <file>); run npx devscene init --upgrade` when `<ws>/pyproject.toml` or `<ws>/uv.lock` is absent;
  - refuses `flow-host: provision: failed — no flow host package <pkg> at <ws>/<pkg>; run npx devscene init --upgrade` for a missing member manifest;
  - then runs `uv lock --check --offline --project <ws>`;
  - then runs `UV_PROJECT_ENVIRONMENT=<env_scripts>/python/.venv uv sync --frozen --all-packages --no-dev --no-editable --project <ws>`.

**Where this layer stops.** Tests only. No behaviour under `cli/src` or `cli/templates` changes here, and `layout.ts` is Task 5's file. These suites are not this task's: `cli/test/flow-host-provision.test.mjs` (Task 6's), and `cli/test/doctor-flow-host.test.mjs` and `cli/test/flow-host-protection.test.mjs` (Task 8's). Task 8 may plant through the helper this task adds.

### Targets

- `cli/test/helpers/fixture.mjs` — one new export, `plantFlowHostWorkspace`.
- `cli/test/setup-worktree-flow-host.test.mjs`, `cli/test/init-provision-python.test.mjs`.
- `cli/test/create-worktree.test.mjs`, `cli/test/setup-worktree-checkout-sparse.test.mjs`, `cli/test/setup-worktree-clone-target.test.mjs`.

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

**Verification:**

- Each edited suite passes, run one at a time as `npm test --workspace cli -- test/<name>.test.mjs`: `setup-worktree-flow-host`, `init-provision-python`, `create-worktree`, `setup-worktree-checkout-sparse`, `setup-worktree-clone-target`.
- The tree guard `test/main-anchor-isolation.test.mjs`, registered over `cli/test/**/*.mjs`, runs as `## The test-run rule` point 7 requires.
- `git grep -n -E 'FLOW_HOST_PROJECT|flowHostProjectDir' -- cli/test` finds nothing outside `doctor-flow-host.test.mjs` and `flow-host-protection.test.mjs`, which are Task 8's, and `flow-walker-hand-off.test.mjs`'s unrelated `DEVSCENE_FLOW_HOST_PROJECT` environment key.
