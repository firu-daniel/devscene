### Task 9 — Prove a third listed package is staged, provisioned and importable, and every console script runs

**Goal:** Two new suites that turn the branch's claims into evidence:

- **(a)** A planted workspace of three trivial packages is staged by `stagePythonPackages`, passes provisioning's checks, is synced with `--all-packages`, and imports through `hr_flow_host_exec`'s `PYTHONPATH`. Nothing is edited except the list given to staging and the shell list `HR_FLOW_HOST_PACKAGES`. The workspace root's file set does not change when a package joins, so the proof leaves `HR_FLOW_HOST_WORKSPACE_FILES` (and `FLOW_HOST_WORKSPACE_FILES`) at their shipped values and needs no edit to either.
- **(b)** `devscene-flow-walker`, `devscene-run-driver` and `devscene-run-summary` each run through `hr_flow_host_exec` against an `init`-ed fixture's `<scriptsDir>/python/`.

**Depends on:**

- **Task 5.** `cli/src/flowHost/stage.ts` → `stagePythonPackages({ workspaceRoot, outDir, packages = FLOW_HOST_PACKAGES })` stages `FLOW_HOST_WORKSPACE_FILES` (`pyproject.toml`, `uv.lock`) from `workspaceRoot` to `outDir`. It then stages, for each name in `packages`, `<name>/pyproject.toml` and `<name>/src/**`, minus `__pycache__` and `*.pyc`. A missing file throws.
- **Task 6.** `cli/templates/scripts/lib/harness-run-lib.sh` assigns `HR_FLOW_HOST_PACKAGES='graphscene devscene-flow-host'` and `HR_FLOW_HOST_WORKSPACE_FILES='pyproject.toml uv.lock'` at source time.
  - `hr_flow_host_provision <src_scripts> <env_scripts>` checks `<ws>/<file>` for each `<file>` of `HR_FLOW_HOST_WORKSPACE_FILES`, and each listed `<ws>/<pkg>/pyproject.toml`. It then runs `uv lock --check --offline --project <ws>`, then `UV_PROJECT_ENVIRONMENT=<env> uv sync --frozen --all-packages --no-dev --no-editable --project <ws>`.
  - `hr_flow_host_exec <scripts_abs> <script> [args…]` execs `uv run --frozen --no-sync --no-cache --project <py> <script> <args…>`. It sets `PYTHONPATH` to `<py>/<pkg>/src` for each listed package, joined by `:`, and sets `UV_PROJECT_ENVIRONMENT=<py>/.venv`.

**Where this layer stops.** Tests only: no source or template changes. Part (b) borrows this checkout's provisioned environment, as every walker suite does (`cli/test/helpers/walker.mjs` → `linkWalkerEnv`, `walkerUnavailable`). It skips with that helper's reason where the environment was never built, and it never builds one. No case reaches the network: `uv` in part (a) is a stub.

### Targets

- `cli/test/python-workspace-list.test.mjs` (new) — part (a).
- `cli/test/flow-host-console-scripts.test.mjs` (new) — part (b).

**Work:**

- [ ] `python-workspace-list.test.mjs`: open with the rule, *"a package joins the shipped workspace by being added to the list: given a third name, staging, provisioning and `PYTHONPATH` take it with no other edit"*. Plant under `os.tmpdir()` a workspace root holding `pyproject.toml`, `uv.lock` (placeholder text) and three packages `alpha`, `beta` and `gamma`. Each package has a `pyproject.toml` and `src/<name>_mod/__init__.py` defining `NAME = '<name>'`. Call `stagePythonPackages({ workspaceRoot, outDir, packages: ['alpha', 'beta', 'gamma'] })` and assert the exact staged list: the root files first, then each package's.
- [ ] In the same suite, copy the staged tree to a fixture's `<scripts>/python/` beside a copy of the template library. Then:
  - Run `hr_flow_host_provision` through `bash -c` with a stub `uv` that appends its argv. Source the library first, then assign `HR_FLOW_HOST_PACKAGES='alpha beta gamma'`, the "list entry".
  - Assert exit `0` and both argv lines.
  - Assert that deleting `gamma/pyproject.toml` gives the `no flow host package gamma` refusal. This is the proof the third member is checked.
- [ ] Still in that suite, call `hr_flow_host_exec` with the same override and a stub `uv` that ignores its arguments and execs `python3 -c 'import alpha_mod, beta_mod, gamma_mod; print(alpha_mod.NAME, beta_mod.NAME, gamma_mod.NAME)'`. Assert stdout `alpha beta gamma` and exit `0`. Skip with a reason naming `python3` where it does not resolve on `PATH`.
- [ ] `flow-host-console-scripts.test.mjs`: open with the rule, *"every console script the flow host declares runs through `hr_flow_host_exec` from the tree `init` writes"*.
  - Build the fixture with `walkerFixture` and link its environment with `linkWalkerEnv`. Skip on `walkerUnavailable()`, and also when the borrowed environment's `bin/` lacks one of the three scripts, naming the provisioning command from `flowHostProvisionInvocation`.
  - For each of `devscene-flow-walker`, `devscene-run-driver` and `devscene-run-summary`, run `bash -c '. <scripts>/lib/harness-run-lib.sh; hr_flow_host_exec "$1" "$2"' _ <scripts_abs> <script>` with no further arguments.
  - Assert that the exit status is the command's own usage status. Assert one stderr line opening with that command's prefix: `flow-walker: `, `run-driver: ` or `run-summary: `. Assert no traceback. Read each command's no-argument status and prefix from `devscene-flow-host/README.md` → `## The command line` and the command modules' `main`. Never take them from a first run's output.

**Verification:**

- `npm test --workspace cli -- test/python-workspace-list.test.mjs` passes.
- `npm test --workspace cli -- test/flow-host-console-scripts.test.mjs` passes, or reports each case skipped with the borrowed-environment reason. A skip is recorded under `**Deviations from plan:**` as an evidence downgrade naming the maintainer's post-merge re-provisioning. Never provision to clear it.
- `git grep -n -E "graphscene|devscene-flow-host" -- cli/test/python-workspace-list.test.mjs` finds no package name: the suite proves the list, not the two shipped names.
