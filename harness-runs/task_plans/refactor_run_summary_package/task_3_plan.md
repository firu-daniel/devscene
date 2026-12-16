### Task 3 — Create the devscene-run-report package, its workspace membership and its toolchain row

**Goal:** Stand up `devscene-run-report/`, a new member of the shipped uv workspace, imported as `devscene_run_report`, holding no code yet. It needs its manifest, its typed package with three internal layers, its README, its place in the repository-root workspace, and its row in `scripts/python-service.sh`. That lets the maintainer lock and sync it (Task 5) before any code moves in. The task prompt fixes its boundary:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- 2026-12-15: the package is named `devscene-run-report`. It may depend on the flow host's `records` and nothing else of the flow host, and on no scene (GraphScene included).
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

The internal layers mirror the flow host's, as `docs/tracescene-research/04-packages-and-bridge.md` → `### 2.3 The other engines' sections` proposes: `commands` over `render` over `records`.

**Depends on:** Task 2, which removed `devscene-run-summary` from `devscene-flow-host/pyproject.toml`. This manifest declares that console script, and two members of one environment must not both declare it.

**Where this layer stops.**

- No module with behaviour lands here. The readers are Task 6's, the renderer Task 7's, the command Task 8's, and the boundary and layer tests Task 9's.
- The README's `## The command line` section is Task 8's.
- Gate 13's legs `13k`–`13m`, which the README names, are added by Task 16.
- No lock, sync or provision runs: Task 5 is the maintainer's. This task does not touch `uv.lock`, `devscene.config.json` → `layers`, or anything under `.claude/`.
- The package list `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` is Task 12's. It will read `['graphscene', 'devscene-flow-host', 'devscene-run-report']`, and the workspace `members` below use that same order.

### Targets

- `devscene-run-report/pyproject.toml` (new).
- `devscene-run-report/src/devscene_run_report/__init__.py`, `py.typed`, `commands/__init__.py`, `render/__init__.py`, `records/__init__.py` (new).
- `devscene-run-report/README.md` (new).
- `pyproject.toml` (repository root) — `[tool.uv.workspace] members`.
- `scripts/python-service.sh` — the package table and its header.

**Work:**

- [ ] `devscene-run-report/pyproject.toml`, in `devscene-flow-host/pyproject.toml`'s layout and with the same `[build-system]`, `[tool.mypy]`, `[tool.ruff]`, `[tool.ruff.lint]` and `[tool.pytest.ini_options]` tables, with these package-specific parts:
  - `[project]`: `name = "devscene-run-report"`, `version = "0.1.0"`, `description = "DevScene's run reports: the run summary, written from a run's records."`, `requires-python = ">=3.11"`, `dependencies = ["devscene-flow-host"]`.
  - `[project.scripts]`: `devscene-run-summary = "devscene_run_report.commands.run_summary:main"`. The module lands in Task 8; an entry point is resolved only when it is run.
  - `[tool.uv.sources]`: `devscene-flow-host = { workspace = true }`.
  - `[dependency-groups] dev = ["ruff", "mypy", "pytest", "import-linter"]`. This group is final here, because the lock taken in Task 5 records it.
  - `[tool.hatch.build.targets.wheel] packages = ["src/devscene_run_report"]`.
  - `[tool.importlinter]`: `root_package = "devscene_run_report"`, `include_external_packages = true`. It holds two contracts. The first is `id = "devscene-run-report-layers"`, type `layers`, over `devscene_run_report.commands`, `devscene_run_report.render` and `devscene_run_report.records`. The second is `id = "devscene-run-report-no-graphscene"`, type `forbidden`, with `source_modules = ["devscene_run_report"]` and `forbidden_modules = ["graphscene"]`. Import-linter cannot narrow an external package, so "the flow host's `records` only" is Task 9's AST test, not a contract here.
- [ ] The package files. `__init__.py` gets a module docstring and `__all__: list[str] = []`. The docstring says *"The rule: this package imports only the standard library, itself and `devscene_flow_host.records` — never another part of the flow host, GraphScene or any other scene — and each module imports the defining module of what it needs"*, and says adopters never import it.
  - `commands/__init__.py` holds the command line over the summary and may import `render`, `records`, `devscene_flow_host.records` and the standard library.
  - `render/__init__.py` holds rendering and writing the summary and may import `records`, `devscene_flow_host.records` and the standard library.
  - `records/__init__.py` holds the summary-only readers and may import `records`, `devscene_flow_host.records` and the standard library.
  - Each layer's docstring carries its own `The rule:` line. `py.typed` is empty.
- [ ] Root `pyproject.toml`: `members = ["graphscene", "devscene-flow-host", "devscene-run-report"]`. `exclude` and the comment stay.
- [ ] `scripts/python-service.sh`:
  - Append `devscene-run-report` to `PACKAGES`, last. Add its `package_row` case, with every field empty as for `devscene-flow-host`: its console script is run through `run-summary.sh`, never `run`.
  - In the header's package-table paragraph, name the fourth row the same way the third is named, and say that `graphscene`, `devscene-flow-host` and `devscene-run-report` are the members of the uv workspace the repository-root `pyproject.toml` declares, locked together in the root `uv.lock`.
  - Add `devscene-run-report` to the `WHERE IT WRITES` list of packages whose `addopts` carry `-p no:cacheprovider`.
  - No code line other than `PACKAGES` and the new case changes.
- [ ] `devscene-run-report/README.md`, its sections in this order:
  - **Who reads this:** a contributor changing this package.
  - `## What it is`: DevScene's reporting package. It holds the run summary's `write` command, `devscene-run-summary`, with its renderer, its template and the readers only the summary uses. It ships in the npm package under `dist/python/` beside the flow host and GraphScene, and `init` copies it under `<scriptsDir>/python/`. Adopters reach it only through `run-summary.sh` and never import it. Recording an agent's report is the flow host's (`devscene-flow-host/README.md`).
  - `## What it may depend on`: the package rule above. The tests follow the same rule, widened only by the `dev` group and the suite's own support modules, never another package's tests. Reading a tracked file of another layer is not an import.
  - `## The layers`: a table of the three layers.
  - `## Running the toolchain`: the lint, typecheck, test and one-file test commands through `scripts/python-service.sh --package devscene-run-report`, each in its own fenced block, plus the one-file form `bash scripts/python-service.sh --package devscene-run-report test tests/<file>.py`.
  - `## Gating`: gate 13's legs `13k`–`13m`, linked to `docs/development.md` → `## 5. Verifying a change`.

  Write no sentence saying the code came from elsewhere or that a name changed.

**Verification:**

- `bash -n scripts/python-service.sh` passes. If the profile refuses it, rely on the shell-parse leg of `bash scripts/typecheck.sh` and record that as an evidence downgrade.
- `grep -n '^members = ' pyproject.toml` prints the three names in the order above, and `grep -n '^PACKAGES=' scripts/python-service.sh` prints four rows ending `devscene-run-report`.
- The type check is expected to report `python-service: check: devscene-run-report lint BLOCKED` and `… typecheck BLOCKED`, not `FAIL`, because the environment is Task 5's. Record that, and anything else, as BLOCKED rather than run.
- Every command in the README sits in its own fenced block.

**Deviations from plan:**

- **Evidence downgrade — `bash -n scripts/python-service.sh`.** The tool layer refused the command (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`). The parse claim rests on the shell-parse leg of `bash scripts/typecheck.sh`, which printed `check-shell-parse: 132 files checked with /bin/bash (bash 3.2.57(1)-release), 0 failed`.
- **Evidence downgrade — the new package's lint and typecheck legs were not run.** `bash scripts/typecheck.sh` printed `python-service: check: devscene-run-report lint BLOCKED` and `python-service: check: devscene-run-report typecheck BLOCKED`, each after `python-service: not provisioned: no synced environment at …/devscene-run-report/.venv`, and the closing line `typecheck: python checks BLOCKED - uv is not on PATH or a package environment is not provisioned; …`. The environment is Task 5's lock and provision, so `ruff`, `mypy` and the `import-linter` contracts have not run over `devscene-run-report/`. Every other leg reported `PASS`, and the run ended `PASS: typecheck`. The Run gates phase's whole-tree `bash scripts/typecheck.sh` run, after Task 5, verifies these legs.
