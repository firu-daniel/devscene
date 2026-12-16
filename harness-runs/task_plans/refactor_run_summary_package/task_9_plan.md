### Task 9 — Hold devscene-run-report to its boundary and layers, and register both tests as tree guards

**Goal:** Make the package's import rule a test that fails. The rule: *the standard library, itself and `devscene_flow_host.records` only — never another part of the flow host, GraphScene or any other scene.* Also hold its three internal layers to their import-linter contracts. Then register both tests as tree guards, so a later change to the package's sources runs them. The task prompt's bar:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
- The new package's boundary test fails on an import of the flow host outside `records`, of GraphScene or of any other scene.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

**Depends on:**

- **Task 3** wrote `devscene-run-report/pyproject.toml` → `[tool.importlinter]`, with the contracts `devscene-run-report-layers` (`commands` over `render` over `records`) and `devscene-run-report-no-graphscene`, and its `dev` group with `import-linter`.
- **Tasks 6, 7 and 8** put the real modules in place, so the real-package cases test code rather than empty layers.

**Where this layer stops.** Tests and their registration only: no module under `src/` changes. Import-linter cannot narrow an external package, which is why "records only" is an AST test rather than a contract (`docs/tracescene-research/04-packages-and-bridge.md` → `### 3.2 The import contracts`). The flow host's own boundary needs no change: its `tests/test_boundary.py` already refuses any import outside its declared dependencies, `devscene_run_report` included.

### Targets

- `devscene-run-report/tests/test_boundary.py` (new).
- `devscene-run-report/tests/test_layers.py` (new).
- `devscene.config.json` — `treeGuards`.

**Work:**

- [ ] `tests/test_boundary.py`, its module docstring opening with *"The rule this file exists to enforce"* and listing *"Deliberately not covered"* as `devscene-flow-host/tests/test_boundary.py` does: a computed module name; an importer bound to another name; an attribute reached through a root; and `tests/` not scanned.
  - `scan(package_dir) -> tuple[list[Path], list[str]]` parses every `.py` under the directory with `ast`. It reads each `import`, each absolute `from … import`, and each `importlib.import_module` / `import_module` / `__import__` call with an absolute string-constant name, recognised exactly as the flow host's `_dynamic_import_target` and `_relative_level` recognise one.
  - Each import gives at most one violation line `<path relative to package_dir>:<line>: <what>`, checked in this order:
    - **(a)** a top-level name in `_SCENES = ("graphscene", "tracescene", "ragscene")` → `imports <top>, a scene`;
    - **(b)** `devscene_flow_host` outside `records`: a module path whose second segment is not `records` (`devscene_flow_host.host…`, `devscene_flow_host.commands…`), a bare `import devscene_flow_host`, or `from devscene_flow_host import <name>` with a name other than `records` → `imports <module>, outside devscene_flow_host.records`, where `<module>` is the module path, or `devscene_flow_host.<name>` for a from-import;
    - **(c)** any other top-level name outside `sys.stdlib_module_names ∪ {"devscene_run_report", "devscene_flow_host"}` → `imports <top>, outside the allowed set`.
- [ ] In the same file, cases on packages planted under `tmp_path`, each asserting the exact violation list:
  - a clean module produces none: `json`; a relative import; `devscene_run_report.render`; `from devscene_flow_host.records.config import read_config`; `from devscene_flow_host.records import config`; `from devscene_flow_host import records`;
  - one case per clause:
    - (a) static `import graphscene`; `from tracescene import x`; `import_module("ragscene")`;
    - (b) `from devscene_flow_host.host.observations import one_line`; `import devscene_flow_host.commands.run_reports`; `import devscene_flow_host`; `from devscene_flow_host import host`; `importlib.import_module("devscene_flow_host.host")`;
    - (c) `from yaml import safe_load`;
  - a relative dynamic import is not flagged;
  - the real package `src/devscene_run_report/` yields no violation, and its `__init__.py` is visited;
  - the manifest's `[project] dependencies` is exactly `["devscene-flow-host"]`, read with `tomllib`, so a widened dependency fails here first.
- [ ] `tests/test_layers.py`, its docstring opening with *"The rule this file exists to enforce"*: the package is `commands` over `render` over `records`, and `graphscene` is imported nowhere. It runs this package's committed `[tool.importlinter]` contracts through `importlinter.cli.lint_imports` with no cache, in a subprocess with `PYTHONPATH` pointed at the package under test. That is the approach of `devscene-flow-host/tests/test_layers.py` → `_PROGRAM`, `_lint`, `_plant`, written here as this suite's own code, not imported. Cases:
  - the real package keeps both contracts;
  - a planted package whose `render` imports `commands` breaks `devscene-run-report-layers`;
  - a planted package with a module importing `graphscene` breaks `devscene-run-report-no-graphscene`.

  Assert on the contract name and the offending import, as the flow host's suite does.
- [ ] `devscene.config.json` → `treeGuards`: append four entries after the flow host's:
  - `{"test": "tests/test_boundary.py", "covers": "devscene-run-report/src/devscene_run_report/**"}`;
  - `{"test": "tests/test_boundary.py", "covers": "devscene-run-report/pyproject.toml"}`;
  - the same two for `tests/test_layers.py`.

  Each covers only this package's own files, so one runner serves every file it matches: `bash scripts/python-service.sh --package devscene-run-report test tests/<file>.py`, the one-file form its README states. That satisfies `harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer whose files its covers glob matches."* Touch no other key.

**Verification:**

- `bash scripts/python-service.sh --package devscene-run-report test tests/test_boundary.py` and `… test tests/test_layers.py` pass.
- `jq '.treeGuards | map(select(.covers | startswith("devscene-run-report/")))' devscene.config.json` prints exactly the four entries, and `jq -e . devscene.config.json` exits `0`.

**Deviations from plan:**

- **Assumption:** `from devscene_flow_host import a, b` is one import, so it gives at most one violation, named by its first name other than `records` (`devscene_flow_host.<that name>`). The plan's "at most one violation line" per import leaves a multi-name from-import open; reversible by emitting one line per offending name in `_imported_modules`.
- `tests/test_layers.py` matches the layers contract's report header only up to `… is not allowed to import`, plus the chain line naming both modules, because `import-linter` wraps that header line before the imported module's name (measured: the first run's output carried `…render is not allowed to import \ndevscene_run_report.commands:`). The contract name and the offending import are still both asserted.
