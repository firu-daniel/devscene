### Task 12 — Ship devscene-run-report in the package list and route run-summary.sh by its verb

**Goal:** Make `devscene-run-report` a shipped package and route `run-summary.sh` by its verb:

- The one list the shipped Python layout is named by gains it, as does the list's shell mirror, so the build stages it, `init` copies it, provisioning checks it and `hr_flow_host_exec` puts its sources on `PYTHONPATH`.
- `run-summary.sh` picks the console script by its first argument: `report` goes to the flow host's `devscene-run-reports`, and everything else to `devscene-run-summary`, now `devscene-run-report`'s.

The plugin's literal calls `run-summary.sh write <branch>` and `run-summary.sh report <branch> <agent> <file>` keep working unchanged.

**Depends on:**

- **Task 3** set the root `pyproject.toml` → `[tool.uv.workspace] members = ["graphscene", "devscene-flow-host", "devscene-run-report"]` and added the `devscene-run-report` row to `scripts/python-service.sh`, making the rows `docs-retrieval-service`, `graphscene`, `devscene-flow-host` and `devscene-run-report`, in that order.
- **Task 5** committed the root `uv.lock` whose `[manifest] members` holds the same three names. `cli/test/python-packages-staged.test.mjs` compares the list with both, and it runs as a tree guard on `cli/src/flowHost/**`.
- **Task 2** declared `devscene-run-reports` in `devscene-flow-host/pyproject.toml`. **Task 8**'s `devscene-run-summary` in `devscene-run-report/pyproject.toml` answers `write <branch>` and refuses anything else with exit `1` and one `run-summary: ` line.

**Where this layer stops.**

- `cli/src/doctor/checks.ts`, `cli/src/generators/writeProtection.ts`, `cli/src/generators/flowHostPackages.ts` and `cli/src/flowHost/stage.ts` already iterate `FLOW_HOST_PACKAGES`, and are not edited.
- The self-adopted `scripts/` copies are Task 15's.
- The fixture proofs that `init` ships the package and that a real environment runs it are Task 13's.
- The READMEs are Task 14's.

### Targets

- `cli/src/flowHost/layout.ts` — `FLOW_HOST_PACKAGES`.
- `cli/templates/scripts/lib/harness-run-lib.sh` — `HR_FLOW_HOST_PACKAGES` and its mirror-table line.
- `cli/templates/scripts/run-summary.sh` — the hand-off and its header.
- `cli/test/run-summary-script.test.mjs` — new cases.
- `cli/test/python-service.test.mjs` — its row constants.

**Work:**

- [ ] `layout.ts`: `FLOW_HOST_PACKAGES = ['graphscene', 'devscene-flow-host', 'devscene-run-report']`, in the root manifest's order. Nothing else in the module changes.
- [ ] `harness-run-lib.sh`, section `THE FLOW HOST'S ENVIRONMENT`: `HR_FLOW_HOST_PACKAGES='graphscene devscene-flow-host devscene-run-report'`, and the mirror-table line's quoted value to match.
- [ ] `run-summary.sh`:
  - After the library and name checks, choose the console script with a bash 3.2 `case "${1-}" in report) rs_script=devscene-run-reports ;; *) rs_script=devscene-run-summary ;; esac`.
  - Pass `"$rs_script"` to both `hr_flow_host_missing` and `hr_flow_host_exec`. The two remedies and their status-`1`/`2` split are unchanged.
  - Header:
    - the hand-off sentence names both scripts and their manifests: `write` goes to `devscene-run-summary` (`devscene-run-report/pyproject.toml` → `[project.scripts]`), `report` goes to `devscene-run-reports` (`devscene-flow-host/pyproject.toml` → `[project.scripts]`), and any other first argument goes to `devscene-run-summary`, which refuses it with its usage;
    - `USAGE`, `EXIT CODES` and `REPRO` stay;
    - the remedy wording that says "the flow host" stays, since it names the shared environment.
- [ ] `run-summary-script.test.mjs`: state the routing in the header's rule. Add cases on an `init`-ed fixture with a stub `uv` first on `PATH`, which prints its argv and `PYTHONPATH` and exits `0`, and with a planted `<scriptsDir>/python/.venv/pyvenv.cfg`:
  - with executable `bin/devscene-run-summary` and `bin/devscene-run-reports` planted, `write feat_x` reaches the stub as `run --frozen --no-sync --no-cache --project <scripts_abs>/python devscene-run-summary write feat_x`;
  - with the same plants, `report feat_x task-plan-writer <stateDir>/scratch/r.json` reaches it as `… devscene-run-reports report feat_x task-plan-writer <stateDir>/scratch/r.json`;
  - the stub's `PYTHONPATH` is `<py>/<pkg>/src` for each of `FLOW_HOST_PACKAGES`, in order, joined by `:`;
  - with only `bin/devscene-run-summary` planted, `report …` exits `2` with nothing on stdout and one stderr line that opens `run-summary: the flow host is not provisioned (`, carries `has no devscene-run-reports` and names `flow-host-provision.sh`.

  Expected argv values are spelled from `hr_flow_host_exec`'s header, never read from a first run.
- [ ] `python-service.test.mjs`: add a constant for the fourth row, `devscene-run-report`, to `ROWS` after `RUNTIME`, and list it in `UNKNOWN_PACKAGE_LINE`. Any per-row expectation that the suite builds from `ROWS` then follows. Where a case spells the three-row list by hand, it spells the four rows.

**Verification:**

- `npm test --workspace cli -- test/run-summary-script.test.mjs` and `npm test --workspace cli -- test/python-service.test.mjs` pass.
- `bash -n cli/templates/scripts/run-summary.sh` passes. If refused, rely on the shell-parse leg of the type check.
- `git grep -n "HR_FLOW_HOST_PACKAGES=" -- cli/templates/scripts/lib/harness-run-lib.sh` prints the three names in `FLOW_HOST_PACKAGES`' order.
