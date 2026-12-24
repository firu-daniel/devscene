# Cross-layer conventions

> **Read this when:** you are implementing, reviewing or planning **any** change — these are the rules that hold in every layer, and they are also the `general` layer's own rules. **Skip when:** never; `.claude/context/cli.md`, `.claude/context/plugin.md`, `.claude/context/docs-retrieval.md`, `.claude/context/graphscene.md`, `.claude/context/devscene-flow-host.md` and `.claude/context/devscene-run-report.md` all assume this one has been read.

**One harness rule, kept whatever else this document says**

- **Every line carries a rule.** This binds every edit to any of this repository's conventions documents — one the harness's analyze command writes, and one a person or an agent makes by hand. Delete the line and ask who now reaches the wrong answer: keep it if a reader you can name would do the wrong thing, or fail to do a required thing, without it; drop it if nobody would. State each rule as a direct instruction, never the argument for it, and write no non-rule prose — a sentence that is not itself a rule: the argument for a rule, narrative, a description of the current code, several citations for one fact, or a rule restated from the document that owns it. A conventions document may carry the one sentence a reader needs to apply the rule correctly at the point of use. The document contract's required parts are never non-rule prose: the `> **Read this when:**` banner, the example, each rule's provenance, the document-level provenance line with any closing clause naming a hand edit, the `## Not determined` entries, and the rule block kept from the shipped skeleton.

## The stack, in the words the rules below use

- **`cli/` is TypeScript** targeting ES2022 under `module`/`moduleResolution: NodeNext`, compiled by `tsc` to `cli/dist/`, run on Node `>=20.11.0`, with `strict`, `noUncheckedIndexedAccess`, `noUnusedLocals` and `noUnusedParameters` on (`cli/tsconfig.json`, `cli/package.json` → `engines`).
- **The published package declares no required runtime dependency.** `cli/package.json` carries no `dependencies` key; every static value import in `cli/src` resolves to a `node:` builtin or a relative sibling, and an erased `import type` from an optional retrieval peer is permitted (`cli/src/retrieval/store.ts`, `cli/src/retrieval/server.ts`).
- **One carve-out: docs retrieval.** Its libraries — the embedded Postgres with its vector and BM25 extensions, the local embedding runtime, the MCP server SDK — are **optional** peer dependencies (`peerDependenciesMeta`), repeated under `devDependencies`, loaded only by a dynamic `import()` on the retrieval path, and a missing one fails with an error naming it and how to install it (`cli/package.json` → `peerDependenciesMeta`; `docs/retrieval.md` → **Loading.**; `cli/src/retrieval/runtime.ts` → `loadRetrievalModule`). Any other package goes through the rule above.
- **`plugin/` is prose and shell.** Markdown **agent and command** contracts carry YAML frontmatter and are the only assets that may; an **instruction** document under `plugin/instructions/` opens on its own H1 with no frontmatter fence (`plugin/instructions/unit_loop_core.md` → the opening `# The unit loop` heading). Guard hooks are `bash` with a **3.2** floor, and a guard's prerequisites are `git` and `jq` 1.5 or newer, plus `readlink` (without `-f`) in `plugin/hooks/git-trust-file-guard.sh`, where a missing or failing `readlink` is a refusal (`plugin/hooks/README.md` → `## Prerequisites`).
- **Every Python layer is Python `>=3.11`**, a `hatchling`-built `src/` layout with its own `pyproject.toml`, linted by `ruff` (`target-version = "py311"`, `line-length = 100`, rule sets `E`, `F`, `I`, `B`, `UP`), typechecked by `mypy` `strict` over `src` and `tests`, tested by `pytest` with `-p no:cacheprovider -rs` (each package's `pyproject.toml` → `[tool.ruff]`, `[tool.mypy]`, `[tool.pytest.ini_options]`). Every member of the root workspace (`pyproject.toml` → `[tool.uv.workspace] members`) shares the root `uv.lock`; `docs-retrieval-service/` is excluded from it and keeps its own `uv.lock`. Each layer's own document carries what is particular to it.
- **Every Python command goes through `scripts/python-service.sh`, run from the repository root**, a non-default package selected with a leading `--package <dir>`; never invoke `uv`, `ruff`, `mypy` or `pytest` directly (`graphscene/README.md`, `devscene-flow-host/README.md`, `devscene-run-report/README.md` → `## Running the toolchain`). **The exception is a package's own console script**: run `graphscene` with `uv run --frozen --no-sync --project graphscene graphscene …` after `provision` (`graphscene/README.md` → `## The command line`), and every shipped console script through the launchers `## The layers` names, never through `bash scripts/python-service.sh run` (`docs/development.md` → **Gate 13**, *"not through `run`"*). `bash scripts/python-service.sh provision`, run outside any sandbox, is the one route that syncs a package environment (`docs/development.md` → **Gate 13**).
- **`schemas/` is JSON Schema**, validated by `ajv` from the workspace root (`package.json` → `validate:config`).

## The layers

| Layer | Path | Owns | Its rules |
|---|---|---|---|
| `cli` | `cli` | The npm package `devscene` — the outer loop's verbs (`cli/src/commands/registry.ts` → `SUBCOMMANDS`), the default TypeScript docs-retrieval backend under `cli/src/retrieval/`, and `cli/templates/`, the files `init` writes into an adopting repository | `.claude/context/cli.md` |
| `plugin` | `plugin` | The Claude Code plugin — agent definitions and their return schemas, commands, instruction cores and forks, `PreToolUse` guard hooks, helper scripts, samples, flow documents | `.claude/context/plugin.md` |
| `docs-retrieval` | `docs-retrieval-service` | The opt-in Python docs-retrieval backend, answering the same `search_docs` tool as `cli/src/retrieval/`, with its `pytest` suite, compose stack and images | `.claude/context/docs-retrieval.md` |
| `graphscene` | `graphscene` | GraphScene, a generic flow-graph navigation library, and its `pytest` suite | `.claude/context/graphscene.md` |
| `devscene-flow-host` | `devscene-flow-host` | The harness's GraphScene host, `devscene_flow_host` — the code that feeds GraphScene the harness's configuration, records, predicates, hooks and functions, the harness's executor, and the commands over it, shipped inside the npm package under `dist/python/` — and its `pytest` suite | `.claude/context/devscene-flow-host.md` |
| `devscene-run-report` | `devscene-run-report` | DevScene's reporting package, `devscene_run_report` — the run summary's command `devscene-run-summary`, its renderers, its templates and the readers only the summary uses, shipped inside the npm package under `dist/python/` — and its `pytest` suite | `.claude/context/devscene-run-report.md` |
| `general` | `.` | Everything else at the root: `schemas/`, `docs/`, `examples/`, `evals/`, the root prose documents and the workspace manifest | this document |

- **`general` is the catch-all and must stay one.** `layers` must contain an entry whose `path` is `.` (`schemas/negative/layers-no-catch-all.json`). A change whose files sit under another layer's path belongs to that layer, never to `general`.
- **Neither shipped half may reach into the other at run time.** `cli/src` names `plugin/` files only in doc comments and in `doctor`'s report text; `plugin/` names `cli/src` files only in prose citations; no module imports across the boundary and no shell asset sources one (`cli/src/doctor/checks.ts`, `plugin/hooks/README.md`).
- **The two halves are coupled by contract, not by import.** The shape of `devscene.config.json` that `plugin/` reads is the one `schemas/devscene.config.schema.json` declares and `cli/src/config/model.ts` mirrors key for key (`cli/src/config/model.ts` → *"The schema is authoritative"*).
- **`cli/` reaches the Python backend only as a process, by names `cli/src/retrieval/pythonBackend.ts` owns.** Every copy outside the compiler is a mirror that module's `MIRRORS.` header declares; an undeclared mirror is a defect (`cli/src/retrieval/pythonBackend.ts` → *"The rule this module exists to enforce"*).
- **The two docs-retrieval backends are one wire with two implementations.** The server name `devscene-docs`, the tool `search_docs` and the permission string `mcp__devscene-docs__search_docs` are the TypeScript side's, and the Python side reproduces them (`docs-retrieval-service/src/devscene_docs_retrieval/wire.py` → `SEARCH_TOOL_NAME`); a client-observable difference is legal only where `docs-retrieval-service/README.md` → **Deliberate wire differences.** names it. Assert parity against the compiled TypeScript under `cli/dist`, never against a copy (`docs-retrieval-service/tests/ts_bridge.py` header); a change to `cli/src/retrieval/` is graded by gate 13c as well as gate 4.
- **A model-pin bump edits the pin constants together with `MODEL_VERSION`, on both retrieval paths where both move** — `cli/src/retrieval/models.ts` and `docs-retrieval-service/src/devscene_docs_retrieval/models.py` (`EMBEDDING_REVISION`, `RERANK_REVISION`, `MODEL_VERSION`) — and the pin table in `docs/retrieval.md` → **Models.** (`docs/development.md` → **Model pins and the drift notice.**).
- **`graphscene/` depends on no harness code.** Harness-side code that drives GraphScene goes in its own `devscene`-prefixed distribution outside `graphscene/`, which depends on `graphscene` (`graphscene/README.md` → `## The boundary`; `graphscene/tests/test_boundary.py`). The library's own boundary is `.claude/context/graphscene.md` → `## What it may depend on`.
- **`devscene-flow-host/` holds only the harness's GraphScene host**: code that feeds GraphScene the harness's configuration, records, predicates, hooks and functions, the harness's executor (`ClaudeExecutor`), and the commands over it. Another DevScene Python integration gets its own `devscene`-prefixed package; code useful without DevScene goes in `graphscene/` (`devscene-flow-host/README.md` → `## What it is`). It imports `graphscene` only as `import graphscene` or `from graphscene import <name in graphscene.__all__>`, never a submodule, and GraphScene never imports it (`devscene-flow-host/tests/test_boundary.py`). **Adopters never import it.**
- **`devscene-run-report/` owns the run summary; recording an agent's report stays in the flow host.** `devscene-run-summary`, its renderers, its templates and the readers only the summary uses live in `devscene_run_report`; `devscene-run-reports` stays in `devscene_flow_host` (`devscene-run-report/README.md` → `## What it is`). It imports only the standard library, itself and `devscene_flow_host.records` — never another part of the flow host, never `graphscene` (`devscene-run-report/tests/test_boundary.py`; the `devscene-run-report-no-graphscene` contract in `devscene-run-report/pyproject.toml`). Adopters reach it only through `run-summary.sh`.
- **The shipped Python workspace's layout has one owner, `cli/src/flowHost/layout.ts` (`FLOW_HOST_PACKAGES`)**: the member list, their place under `dist/python/` and under the adopter's `<scriptsDir>/python/`, and the `<scriptsDir>/python/.venv` environment `flow-host-provision.sh` builds. Its `MIRRORS.` header declares `HR_FLOW_HOST_PACKAGES` in `cli/templates/scripts/lib/harness-run-lib.sh`, and the root `pyproject.toml`'s `[tool.uv.workspace] members` lists the same names in the same order. **Launch a shipped console script only through `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_flow_host_exec`**, with no bash fallback; `flow-walker.sh` exits `2` on an unprovisioned checkout, naming `flow-host-provision.sh` (`cli/templates/scripts/flow-walker.sh` and `cli/templates/scripts/run-summary.sh` headers).
- **A root-workspace member depending on another sources it `{ workspace = true }`** (`devscene-flow-host/pyproject.toml`, `devscene-run-report/pyproject.toml` → `[tool.uv.sources]`).

### Where a new responsibility goes

| The new thing is… | It goes in |
|---|---|
| behaviour of this CLI itself | a module under `cli/src/<area>/` |
| a file a future adopter receives | `cli/templates/`, mirroring the path it lands on in the adopting repository |
| a shape `devscene.config.json` may take | `schemas/devscene.config.schema.json` first, then its readers |
| a contract an agent or a flow reads | `plugin/agents/`, `plugin/commands/` or `plugin/instructions/` |
| behaviour of the Python docs-retrieval backend | a module under `docs-retrieval-service/src/devscene_docs_retrieval/` |
| generic flow-graph navigation | `graphscene/src/graphscene/` |
| code that feeds GraphScene the harness's configuration, records, predicates, hooks or functions, the harness's executor, or a command over it | `devscene-flow-host/src/devscene_flow_host/` (`devscene-flow-host/README.md` → `## What it is`) |
| the run summary — its `write` command, renderer, template, or a reader only the summary uses | `devscene-run-report/src/devscene_run_report/` (`devscene-run-report/README.md` → `## What it is`) |
| any other harness-side Python integration | its own `devscene`-prefixed package outside `graphscene/`, `devscene-flow-host/` and `devscene-run-report/` (`devscene-flow-host/README.md` → `## What it is`) |
| a measured fact or a decision of record | `docs/`, and nowhere else |

**A responsibility that already has a home does not get a second one.** A layer's own monopolies are in its document — the `cli` layer's in `.claude/context/cli.md` → `## How a module in this layer is written`, the `plugin` layer's in `.claude/context/plugin.md` → `## Guards, the shared library and the helper scripts`. The cross-layer one is `cli/src/retrieval/pythonBackend.ts`'s name monopoly and its declared mirrors (`## The layers`).

**Before adding a copy of anything, grep for it**, and import the owner instead (`cli/src/core/repoPaths.ts` header).

### The order files are created, so a half-built feature is still coherent

Contract before consumer, always.

1. **A configuration key** — `schemas/devscene.config.schema.json`, then `cli/src/config/model.ts`, then `cli/src/config/check.ts`, then `docs/config.md` §5. These four are one contract; a key missing from any of them is a defect (both source modules' headers).
2. **A CLI subcommand** — the module under `cli/src/commands/` exporting its own `Subcommand`, then its row in `SUBCOMMANDS` (`cli/src/commands/registry.ts`). Edit nothing else to make the command appear.
3. **A plugin contract** — the asset itself with valid frontmatter, then the instruction or command that dispatches it, then every file that cites it. A contract nothing dispatches and a dispatch of a contract that does not exist are both defects; `plugin/agents/README.txt` → `Sample fixture pointers` gives the regeneration commands for sample pointers.

**A rename in `plugin/` is an edit to every file that quotes the string.** Before changing a field name, a dispatch key or a quoted literal in `plugin/`, `grep -rn` the exact string across `plugin/` and edit the whole result set (`## Commit-message policy` → **Changing any fixed subject is a multi-file edit.**).

## Configuration is the source of truth, and it is read at run time

**`devscene.config.json`, at the adopting repository's root, is the source of truth for everything that varies between adopters**: each consumer re-reads it on each run, from the root it resolved for itself; nothing caches it and nothing mirrors it.

- **Never freeze a configured value into a generated file.** An outer-loop script is copied byte for byte, not rendered (`docs/cli.md` → *"Two families land in `scriptsDir`"*).
- **Every path in `devscene.config.json` is repo-relative**, resolved against a **bare** `git rev-parse --show-toplevel` — never a hardcoded absolute path, never a substitution nested inside another command, never a value stashed across tool calls (`docs/config.md` → `## 1. The three resolution classes`; `cli/src/core/git.ts` → the header's invariant 2). `treeGuards[].test` is the one path value spelled as the single-file test command's argument instead (`docs/config.md` → `treeGuards`).
- **The Python docs-retrieval backend reads `devscene.config.json` read-only, for `docs.root` and `layers[]` only**, from the repository its `--repo` names (`docs-retrieval-service/src/devscene_docs_retrieval/service.py`).

**Serialized names and in-language names are the same identifiers in the TypeScript readers.** Every key of `devscene.config.json` is `lowerCamelCase`, and the interface property that reads it carries that key verbatim (`projectName`, `stateDir`, `scriptsDir`, and `name` / `path` / `conventions` inside a `layers` entry); introduce no mapping layer, and read the schema's `properties` against `cli/src/config/model.ts`'s interfaces key for key. A Python package names the attribute in snake_case, and its own conventions document states the mapping (`.claude/context/graphscene.md`; `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`).

**Import a shared constant from its owner, never retype it**: `CONFIG_FILENAME` and `CONFIG_VERSION` in `cli/src/config/model.ts`; `EXIT` in `cli/src/core/errors.ts`; the action markers, labels and order in `cli/src/core/report.ts`; the Python backend's names in `cli/src/retrieval/pythonBackend.ts`; the safe-prefix set in `plugin/hooks/lib/harness-config-lib.sh`; the deny-by-basename set in `plugin/hooks/autonomous-script-allowlist-guard.sh`. Type a mapping over a union as a total record (`cli/src/core/report.ts` → `Reporter.counts`).

- **A persisted key is owned by the module that owns its artifact**: the machine-registry keys `REGISTRY_FILENAME`, `REGISTRY_SCHEMA` and `REGISTRY_FILE_MODE` by `cli/src/machine/registry.ts`, whose header declares the mirror `MACHINE_REGISTRY_FILENAME` in `cli/templates/scripts/autonomous-watcher.sh`. A mirror the owning header does not declare is a defect.
- **An environment-variable name is a constant with an owner**: `CLAUDE_HOME_VARIABLE` (`cli/src/machine/paths.ts`) and `SELF_ADOPT_ENV` (`cli/src/commands/init.ts`), read through the constant and never retyped as a literal, including in a message that names it. The Python form of this rule is `.claude/context/docs-retrieval.md` → `## Constants, keys and environment variables`.

## Shared code, and where it lives

- **A value or behaviour two `cli/src` areas need has one owner**: area-independent machinery in `cli/src/core/`, a value of one area's domain in that area, imported by the other (`cli/src/machine/registry.ts` imports `repoSlug` from `cli/src/daemon/units.ts`).
- **The flows' shared prose is `plugin/instructions/*_core.md`**: a mode-free core carries the flow, and a **thin fork** overrides only what the mode changes; never a second copy (`plugin/instructions/README.md`).
- **The Python layers share one toolchain runner, `scripts/python-service.sh`**, and each package is its own distribution; a package reaches another only through the surface `## The layers` names.

## Registries and dispatch tables

Each of these tables routes a name to an implementation and is the single list of its kind; add a row there, never a second list beside it.

- The `cli` layer's tables (`SUBCOMMANDS`, `GLOBAL_OPTIONS`, `SIGNALS`) are `.claude/context/cli.md` → `## How a module in this layer is written`.
- The `plugin` layer's registries, `plugin/hooks/hooks.json` among them, are `.claude/context/plugin.md` → `## Registries — a name routed to an implementation`.
- `devscene.config.json` → `layers` routes a changed path to the layer that owns it and to that layer's rules document.
- `scripts/python-service.sh`'s package table is what gate 13 and `provision` iterate (`docs/development.md` → **Gate 13**).

## Output, logging and errors

The CLI's output and error rules — `Reporter`, `HarnessError`, `internal` — are `.claude/context/cli.md` → `## How a module in this layer is written`; a guard hook's output rule is `.claude/context/plugin.md` → `## Guards, the shared library and the helper scripts`.

**The Python backend mirrors the CLI's error shape** (`.claude/context/cli.md` → **Errors carry their own exit code.**): one anticipated-failure type, `ServiceError`, turned into an exit status only by `cli.main`, anything else propagating with its traceback (`docs-retrieval-service/src/devscene_docs_retrieval/errors.py` → *"The rule this module exists to enforce"*; details in `.claude/context/docs-retrieval.md` → `## Errors and output`).

## Shell assets

- **`#!/usr/bin/env bash`** on every shell file; `*.sh` and `githooks/*` are checked out with LF (`.gitattributes`).
- **A sourced library sets no shell options** — `plugin/hooks/lib/harness-config-lib.sh` and `cli/templates/scripts/lib/harness-run-lib.sh` leave the sourcing shell as they found it.
- **Never `git add -A` or `git add .`.** Stage an explicit repo-relative path set: a flow's commit point names a unit or an artifact kind and the commit wrapper derives the set (`cli/templates/scripts/commit-on-branch.sh` → THE STAGE SET; `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_stage_set`); the watcher's and `remote-run.sh`'s artifact commits commit one path through `hr_commit_placed` (`cli/templates/scripts/lib/harness-run-lib.sh`).
- **A command an unattended run issues must be spellable as a literal.** For a wrapper the script-allowlist guard vouches for, a `$(…)`, a backtick, a pipe, a `<`, a `>` other than a descriptor duplication or `/dev/null`, a braced expansion other than a bare `${IDENT}`, or a `$` inside the `.sh` path withdraws the permit (`plugin/hooks/autonomous-script-allowlist-guard.sh`). **A call to a main-checkout wrapper — `commit-on-branch.sh`, `push-branch.sh`, `refresh-branch.sh`, `launch-sandboxed-gates.sh` under `<MAIN_REPO>` — carries no `$` at all**, the commit subject included (`plugin/instructions/autonomous_pause_and_ledger.md` §1.6; `plugin/instructions/dispatch_discipline_instructions.md` → `## Commit mechanics`; for the launcher, the `<gate_launcher>` row of `plugin/instructions/plan_orchestration_instructions_autonomous.md`).

## Documents of record

- **A measured fact states what was measured, the command and the exact message** (`docs/development.md`, opening).
- **A deferral cites a numbered roadmap item, and that number has a row** in `docs/development.md` → `## 6. The roadmap this tree defers to`.
- **Record an engine-level divergence between the two docs-retrieval backends** in `docs-retrieval-service/README.md` → `## The seam, as found`, never as a normalised output or a loosened comparison (`docs-retrieval-service/README.md` → **Where byte parity is asserted.**).
- **`examples/notes-app/` has two obligations.** Its run artifacts under `examples/notes-app/devscene/` and the prose of its `.claude/CLAUDE.md` and `.claude/context/` documents are a **frozen capture**: never edit them, and never grade them by a criterion introduced after their date. Its own source and toolchain, and every other file `init` rendered into it (`examples/notes-app/.claude/settings.autonomous.json` among them, re-rendered whenever a token-carrying `cli/templates/` file changes), are **live** and maintained. Nothing there is a rule for this repository (`examples/notes-app/README.md` → *"The capture is frozen; the fixture is live"*).
- **This repository has adopted its own harness**: `devscene.config.json`, `.claude/`, `harness-runs/`, `githooks/` and the generated wrappers under `scripts/` are `init`'s output in this checkout; `scripts/` also carries hand-written scripts `init --force` does not regenerate, `scripts/run-gates.sh` among them (`docs/development.md` → `## 5. Verifying a change`). A rule read off `harness-runs/` describes a run, not this project.

## The testing bar

**Each layer's runner is fixed**: `node --test` over `cli/test/*.test.mjs` with `node:assert/strict` for `cli`, whose `pretest` compiles first so every test runs against `cli/dist/cli.js`; `pytest` over each Python package's `tests/`, through `scripts/python-service.sh` (`cli/package.json` → `scripts`; `docs-retrieval-service/README.md` → `## Testing`; `graphscene/README.md` → `## Running the toolchain`).

- **Never create a fixture inside this checkout, and never aim a test at this repository.** The `cli` suite builds a throwaway fixture repository under `os.tmpdir()` (`cli/test/helpers/fixture.mjs`); the Python suites plant files under `tmp_path` or the system temp directory (`docs-retrieval-service/tests/conftest.py` → *"No fixture is created inside this checkout."*; `graphscene/tests/test_boundary.py` → `_plant`). Reading a tracked file as read-only test input is allowed (`cli/test/prompt.test.mjs`; `devscene-flow-host/tests/test_graphscene_dependency.py` → `_WORKSPACE`, `_LOCK`).
- **The `cli` suite uses no mocking framework.** Its substitutes are the throwaway fixture repository, a subprocess run of the built CLI with a piped stdin, and constructor-injected sinks (`ReporterOptions`). The Python layers' substitutes are their own documents' (`.claude/context/docs-retrieval.md` → `## Testing — what "done" means here`; `.claude/context/graphscene.md` → `## Tests`).
- **A test file opens with the rule it exists to enforce**, stated in its header before any case, naming any documented behaviour it deliberately leaves uncovered (`cli/test/daemon.test.mjs`, `cli/test/init.test.mjs`); in a Python layer, the module docstring opening *"The rule this file exists to enforce"* (`graphscene/tests/test_boundary.py`, `devscene-run-report/tests/test_boundary.py`).
- **Assert against the contract stated literally, not against what generated the output.** The deliberate inversion is the byte-for-byte comparison in `cli/test/outer-loop-scripts.test.mjs`, whose header argues it.
- **Guard the source only where behaviour cannot be reached from a behavioural test**, with the reason written down (`cli/test/prompt.test.mjs`).
- **A probe that proves a check becomes a committed test** holding the breaking input as data; never plant a file in the source tree and delete it before the commit (`plugin/instructions/probe_route.md` → `## The route`).
- **The verification commands are `commands.typecheck` and `commands.test`** in `devscene.config.json`, both exiting zero. Run a gate **without a pipe**.
- **The one command that runs a single test file, from the repository root:** `npm test --workspace cli -- test/<name>.test.mjs` for `cli`; for a Python layer, `bash scripts/python-service.sh [--package <dir>] test tests/<file>.py`, in the form that layer's document gives. `commands.test` (`bash scripts/test.sh`) runs every automatable gate and narrows to no file. Run the single-file command as one plain foreground command: never prefix a `cd`, never pipe or redirect its output, never start it in the background; a run the tool layer moves to the background is recorded as not run, never a pass (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`).
- **Read a captured `cli` run's counts and exit status, never a terminal's output format**: Node 20 and 22 print a TAP summary (`# tests <n>`, `# pass <n>`, `# fail <n>`) when captured. Never narrow a run with `--test-name-pattern`: a pattern naming only a `t.test` subtest skips its parent and reports the file as passing with nothing run.
- **A test that reads a tree of this repository's files as text** — rather than one module or one fixed file — **has its entry in `devscene.config.json` → `treeGuards`**, `test` spelled as the single-file command's argument (`test/<name>.test.mjs` for `cli`, `tests/<file>.py` for a Python layer) and `covers` the repo-relative glob of the files it reads; when that entry lands is `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 8's (`docs/config.md` → `treeGuards`). A test reading one fixed file is not a tree guard.
- **The full bar is `docs/development.md` → `## 5. Verifying a change`**: its gates define done, and it is the authority for which gates exist. `scripts/run-gates.sh` reports a gate or leg whose cache, environment or tool is missing as `BLOCKED` or `SKIPPED`, counted among neither passes nor failures; read its `== gates this script cannot run` block and closing `run-gates:` line, never the exit status alone.
- **Nothing in this tree names a location on the machine that wrote it**, and no generator template is committed into the adopter's own dot-namespace; never commit a Python package's `.venv`, `.mypy_cache`, `.ruff_cache`, `.pytest_cache` or `__pycache__` (`docs/development.md` → gate 6a).

## What accompanies a new unit of each kind

| New unit | What must land with it |
|---|---|
| A module under `cli/src/` | A header comment stating what the module owns and, where it exists to hold a rule, that rule in the words *"The rule this module exists to enforce"*. |
| A CLI subcommand | Its `Subcommand` row in `SUBCOMMANDS`, a `summary`, and a case in the suite that runs it against a throwaway fixture. |
| A configuration key | The schema property, the model field with the schema's description condensed to one line, the check-module entry, the `docs/config.md` §5 row, and either a consumer or a written statement of which work delivers one. |
| A generated or copied artifact | Its row in `cli/src/core/writer.ts`'s re-run-contract table with its write policy, and an idempotence assertion — a second `init` changes nothing the first one wrote. |
| A negative schema fixture | Its file in its schema's family **and** its chained `node schemas/validate.mjs test … --invalid` assertion in that family's `package.json` script: `schemas/negative/<name>.json` → `validate:config:negative`, with its sentence in `schemas/negative/README.md`; `graphscene/tests/fixtures/flow_graph/schema_negative_<name>.json` → `validate:graphscene-schema:negative`, plus its `_FIXTURE_NAMES` entry in `graphscene/tests/test_flow_graph_schema.py` and its `_SCHEMA_NEGATIVES` entry, with the path of its one change, in `graphscene/tests/facade/test_loading.py` (`schemas/negative/README.md`; `docs/development.md` → **Gate 3**). |
| A fixture a check rejects rather than a schema | A schema-valid file isolating one violation, listed in `validate:graphscene-schema`: `graphscene/tests/fixtures/flow_graph/vocabulary_negative_<name>.json` with its expected violation in `_NEGATIVES` in `graphscene/tests/engine/test_vocabulary.py` and its `_VOCABULARY_NEGATIVES` entry, with that violation's path, in `graphscene/tests/facade/test_loading.py`; `graphscene/tests/fixtures/flow_graph/static_negative_<check_id>.json`, a copy of `valid_generic.json` with one change, with its expected violation in `_NEGATIVES` in `graphscene/tests/engine/test_references.py` (a reference check) or `graphscene/tests/engine/test_static_check.py` (a graph check) and its `_STATIC_NEGATIVES` entry, with that violation's path, in `graphscene/tests/facade/test_loading.py`. A fixture a schema must reject belongs in the row above, never here. |
| A detection preset or signal row | A repository fixture shaped like that stack, added through `stackCase` in `cli/test/stack-presets.test.mjs`. |
| An agent definition | Frontmatter with `name`, `description`, `tools` and `model: inherit`; its `plugin/schemas/<agent>.return.json` return schema, described field for field in its `### Return fields` (`cli/test/agent-return-schemas.test.mjs` header); the instruction or command that dispatches it; and `${CLAUDE_PLUGIN_ROOT}`-rooted citations that resolve. |
| A guard hook | Its `hooks.json` registration; a cheap top-level string filter ahead of any `git` or `jq` work when it fires on every `Bash` call and keys on a string known before the configuration is read, otherwise a header paragraph arguing why it has none (`plugin/hooks/README.md` → `## Prerequisites`); its row in `plugin/hooks/README.md`'s outcome table; and a reproduce-by-hand invocation that works. |
| An outer-loop script | Its row in the shipped table with `agentInvocable` set deliberately, the permission-profile entries that flag implies, and a deny-list entry where it must not be agent-runnable — `agentInvocable: false` alone withholds nothing. |
| A test reading a tree of files as text | Its `devscene.config.json` → `treeGuards` entry (`## The testing bar`). |
| A persisted machine-state key | Its constant in the module that owns that artifact, and any shipped-template mirror declared in that module's header. |
| A name the Python backend is reached by | Its constant in `cli/src/retrieval/pythonBackend.ts`, and every copy outside the compiler declared in that module's `MIRRORS.` header. |
| A change to the runtime dependencies of a root-workspace member | A re-lock of the root `uv.lock` (`bash scripts/python-service.sh --package devscene-flow-host lock`), which `devscene-flow-host/tests/test_graphscene_dependency.py` checks (`devscene-flow-host/README.md` → `## The lock follows GraphScene`). |
| A model-pin bump | The pin constants and `MODEL_VERSION` on both retrieval paths where both move, and the pin table in `docs/retrieval.md` → **Models.** |
| A Python package | Its own `layers` entry and conventions document, through the remedy `plugin/agents/task-plan-writer.md` → `undescribed-layer` names, never written by the implementing run; its row in `scripts/python-service.sh`'s package table; and its gate 13 legs in `docs/development.md` → `## 5. Verifying a change`. A package shipped in the npm package also takes its `FLOW_HOST_PACKAGES` entry in `cli/src/flowHost/layout.ts`, the same name in the same place in `HR_FLOW_HOST_PACKAGES` and the root `pyproject.toml`'s `[tool.uv.workspace] members`, and a re-lock of the root `uv.lock` (`cli/src/flowHost/layout.ts` → `MIRRORS.`). |
| A prose document under `docs/` | Its own statement of who reads it and what it owns. |

## Commit-message policy

**Subject form:** `<prefix>: <Description>`, at most 72 bytes (`cli/templates/scripts/lib/unit-commit-lib.sh` → `UCL_SUBJECT_MAX`).

**Per commit class the flow builds** (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_unit_prefix`, `ucl_branch_prefix`):

| Commit class | Prefix |
|---|---|
| New work — a story task's commit (row `A`, or the supervised item loop) | The branch name's leading token if it is `feat`, `fix` or `refactor`, else `chore`. |
| A fix to existing work — the review-fix rows' commits | `fix` |
| A user-review fix item (row `UR-A`) | Must Fix `fix`; Should Fix `refactor` or `chore`, through `--prefix`; Nice to Have `chore`. |
| A document the docs phase (`--artifact docs-document`) or a docs catalog run (`--artifact docs-catalog-document`) writes | `docs` (`ucl_document_subject`). |
| Any other run artifact the flow emits on its own behalf | Its fixed form below. |

Which prefixes a commit made outside the flow may take is in `## Not determined`.

**Unit subjects are built, never written.** A unit commit is made by `scripts/commit-on-branch.sh --unit`, and its subject is `<prefix>: <unit label> — <short title>`, built by `cli/templates/scripts/lib/unit-commit-lib.sh` from the readiness index:

- `<prefix>` is the class's token from the table (`ucl_unit_prefix`); `--prefix refactor|chore` is taken only for a user-review Should Fix.
- `<unit label>` names the unit and, for a finding, the review it came from: `Task 3`, `Code review finding 2`, `Parity review finding 1`, `Architecture review finding 1`, `Skeptic review finding 1`, `QA finding 1`, `Test fix 1`, `User review finding 4` (`ucl_unit_label`).
- `<short title>` is the readiness entry's title with its `_(layer: …)_` / `_(points: …)_` markers removed, `` ` ``, `$`, `|`, `<` and `>` dropped, cut at the last word boundary that keeps the subject within 72 bytes; when no word fits, the title and its ` — ` are dropped and the unit label survives (`ucl_short_title`, `ucl_subject`).

**A document commit's subject is built too**: `docs: <new|update> <title>` for `docs-document`, `docs: <title>` for `docs-catalog-document`, at most 72 bytes, the title read from the document's first `# ` heading, or from its file name without `.md` when there is none or no word of it fits (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_document_subject`).

**A unit's record goes on one body line, never in the subject**, lower-case, at most one, in this precedence: `record disposition of <token> — <cause>`, `mark <token> already passing — <cause>`, `mark <token> done — <set>` when no work file was staged (`ucl_body_record`). `<token>` is `Task K` or `Finding K`; the cause is read from the `**Cause:** ` line of the unit's detail file, never from an argument (`cli/templates/scripts/commit-on-branch.sh` → THE SUBJECT AND ITS RECORD). Its readers match the substring on any line of the message, the leading word case-insensitively (`plugin/instructions/improvement_observations_instructions.md` → **The match's one case rule.**).

**Attribution trailers are forbidden** — no `Co-Authored-By:`, no `Claude-Session:`, no trailer naming an agent, a model or a session (`cli/templates/claude/settings.autonomous.json` → `attribution` and its *"COMMIT ATTRIBUTION IS OFF"* comment).

**Merge commits** `refresh-branch.sh` writes are bound by the trailer ban only: `Merge branch '<base>' into <branch>` or `Merge remote-tracking branch 'origin/<base>' into <branch>`, as `git merge` spells it.

**Fixed-form subjects — exempt from the length cap, and passed byte for byte with their case as written.** A flow commit point's subject is declared in `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`'s table (with `ucl_review_kind_subject` and `ucl_ui_pass_subject`), the built subjects of `docs-document` and `docs-catalog-document` excepted, reached through `commit-on-branch.sh --artifact <kind>` or `--unit`, including from the flow host (`devscene-flow-host/src/devscene_flow_host/host/commit_points.py` → `commit_artifact`); the rest are written by the watcher and the commands that drop inbox files. Substitute `<branch>`, `<entry-id>`, `K`, `<n>` and `<k>` verbatim; never re-case or truncate one.

- `chore: Add branch statistics for <branch>`
- `chore: Add flow-progress ledger for <branch>`
- `chore: Add run summary for <branch>`
- `chore: Add task plan for <branch>`
- `chore: Add UI-test plan for <branch>`
- `chore: Add user-review fix plan for <branch>`
- `chore: add code review for <branch>`
- `chore: add docs checklist for <branch>`
- `chore: add task prompt for <branch>`
- `chore: add user review for <branch>`
- `chore: Apply end-of-run fixes for <branch>`
- `chore: Commit re-screened input edit for <branch>`
- `chore: Fix plan <n> round <k> for <branch>` and `chore: Fix plan <n> round <k> partial for <branch>` — `plugin/instructions/plan_review_rounds.md` looks the previous round's commit up as `chore: Fix plan <N> round <iteration − 1> for <branch>`, the same subject
- `chore: Flow progress <entry-id> for <branch>`
- `chore: Log dispatch additions for <branch>`
- `chore: Log improvement observations for <branch>`
- `chore: Mark UI test K passing for <branch>` — `plugin/instructions/plan_orchestration_instructions_core.md` spells the number `N`, the same subject
- `chore: Plan round <n> for <branch>` and `chore: Plan round <n> partial for <branch>` — `plugin/instructions/plan_review_rounds.md` looks the previous round's commit up as `chore: Plan round <iteration − 1> for <branch>`, the same subject
- `chore: Record clarification digest for <branch>`
- `chore: Record docs targets for <branch>`
- `chore: Record graph hash for <branch>`
- `chore: Record lessons for <branch>`
- `chore: Record run analytics for <branch>` — written by the run watcher (`cli/templates/scripts/autonomous-watcher.sh` → `run_analytics_subject`)
- `chore: Record run reports for <branch>`
- `chore: Update branch statistics for <branch>`

**Re-derive that list, never carry it over:** probe `${CLAUDE_PLUGIN_ROOT}` and `scripts` for `docs`/`feat`/`fix`/`refactor`/`chore`/`test`/`research` subjects carrying a `<branch>` / `$branch` / `${branch}` / `%s` / `<entry-id>` / `K passing` / `N passing` token; widen the probe for a new fixed subject carrying none of them. Left out, by class: `chore: add qa review for <branch>` — its flow forbids emitting it (`plugin/instructions/plan_orchestration_instructions_core.md` → *"there is no `chore: add qa review for <branch>`"*); and the worked examples `chore: Add branch statistics for ${branch}` (a comment in `plugin/hooks/autonomous-script-allowlist-guard.sh`) and `chore: Flow progress A1.5f for <branch>` (an `e.g.` in `plugin/instructions/autonomous_pause_and_ledger.md`).

**Changing any fixed subject is a multi-file edit**: its row in `ucl_artifact` (or the script that owns it), both copies of the library (`cli/templates/scripts/lib/` and the self-adopted `scripts/lib/`), and every flow file that quotes it.

## Workflow files

**An unattended run never commits a change to a file under the repository root's `.github/workflows/`.** The harness's push sends none in any unattended run: a local run parks for the owner to push those commits by hand, and in a job the run fails. A plan gives such a change a step of its own: the tasks commit everything else, the run parks at that step with a clarification question carrying the exact change, the owner applies and pushes it by hand in a supervised session, and the run resumes on the answer and checks the change on the branch tip (`scripts/push-branch.sh` → `NO UNATTENDED PUSH CHANGES A WORKFLOW FILE`).

## Reference implementation

**This project has a single implementation and is kept in parity with nothing**: `phases.parity` is `false`, and no finding may cite a reference source. `ARCHITECTURE.md` → `## 7. The seam: what an adapter would have to carry` describes a hypothetical second engine, never a reference to hold this tree to. The byte parity `docs-retrieval-service/` keeps with `cli/src/retrieval/` is an internal contract between two layers (`## The layers`), not a `phases.parity` reference.

## Example — the shape a rule takes here

> **Every name the Python backend is reached by is spelled once, in `cli/src/retrieval/pythonBackend.ts`, and each copy outside the compiler is a declared mirror.** Its `MIRRORS.` header lists each copy and what it holds — `cli/templates/scripts/docs-search-server.sh` holds `PYTHON_RETRIEVAL_COMMAND`, `docs-retrieval-service/src/devscene_docs_retrieval/store.py` holds `DATABASE_URL_ENV` — so a change to the console script's name is an edit to the constant and every mirror the header names, and a copy the header does not name is a defect even when its value is right (`cli/src/retrieval/pythonBackend.ts` → *"The rule this module exists to enforce"*).

## Not determined

- Application-UI conventions — the localization, theming and sizing accessors, the navigation module and the route and screen registries, the test-attribute convention an interactive test locates elements by and the shared helper that applies it — are not stated by any source, and `phases.qa` is `false`. What would settle them: a change adding a user-facing surface, whose implementer raises them as a `stale-rule` entry for a supervised `/devscene:analyze` re-run or a hand edit. The documents under `examples/notes-app/.claude/context/` are a frozen capture and are not rules for this repository.
- Whether a **standalone** shell script — neither a guard hook nor a sourced library — must use `set -euo pipefail` is not stated; the pattern is observed only. What would settle it: a line in `plugin/hooks/README.md` or `docs/development.md` stating the requirement.
- What an implementer does with the configuration key `design.source` is not settled: it is declared in the schema with no consumer and no reporter, recorded as a standing debt in `docs/development.md` → `## 6. The roadmap this tree defers to`. What would settle it: the design-source coupling landing with its reader and a check that names an unset value.
- The field names and value units of an evaluation case are provisional: `evals/README.md` states the `case.yaml` envelope is known from `--help` output alone. What would settle it: one run against the real runner, recorded in that README.
- Whether a guard must carry `set -f` is not stated: `plugin/hooks/README.md` → `## Prerequisites` names only `set -u`, `plugin/hooks/autonomous-protected-branch-guard.sh` argues its use under *WHY `set -f`*, and `plugin/hooks/git-commit-branch-guard.sh` runs without it. What would settle it: a line in `plugin/hooks/README.md` making it directory-wide or per-guard.
- Whether a mocking aid may be used in the Python layers is not stated as a cross-layer rule: `docs-retrieval-service/tests/fakes.py` imports `unittest.mock`, `devscene-flow-host/tests/test_planning_run.py` and `devscene-run-report/tests/test_run_summary_command.py` (`_repo`) use `monkeypatch`, `graphscene/tests/test_boundary.py` uses neither. What would settle it: a line in `docs/development.md` or each package README stating whether `unittest.mock`, `monkeypatch` or a third-party mocking package is admitted; tracked for `graphscene` in Issue #441.
- Whether the Python layers' shared toolchain settings (`ruff` rule sets and line length, `mypy` strict, `pytest` options) are a requirement a new package must copy or only the current packages' choice is not stated: every package's `pyproject.toml` carries them and no source requires them. What would settle it: a line in `docs/development.md` → **Gate 13** or a package README.
- Commit messages made outside the flow — whether the prefix vocabulary is closed, which tokens it admits, which prefix each class takes (restructuring, documentation prose, a research record, housekeeping), and whether the first word after the prefix is capitalized — are not stated by any source. Observed: `ucl_unit_prefix` / `ucl_branch_prefix` emit `feat`, `fix`, `refactor` and `chore`; `git log --format=%s` also carries `docs` and `research` subjects, and merged subjects in history mostly start lower-case while the built unit subject leads with a capitalised unit label. What would settle it: a line in `CONTRIBUTING.md` or `docs/development.md` stating the vocabulary, the per-class prefixes and the capitalisation rule.
- Whether the plugin contracts sit downstream of the schema and `cli/src/config/model.ts` when the shape of `devscene.config.json` changes, and whether a plugin contract reading a shape the schema does not carry is a defect, is not stated by any source; schema-first within `schemas/` and `cli/` is `### The order files are created, so a half-built feature is still coherent` item 1. What would settle it: a line in `ARCHITECTURE.md`, `CONTRIBUTING.md` or `docs/development.md` stating the direction.

_Written by `/devscene:analyze` in `existing` mode, merging the previous document, from the repository root: the configuration, the root and package manifests, `cli/src/` module headers, `cli/test/` headers, the plugin's agents, commands, schemas and instruction cores, the shipped scripts under `cli/templates/scripts/`, `docs/`, the package READMEs, and the fixed-form-subject probe over `${CLAUDE_PLUGIN_ROOT}` and `scripts`; edited by hand after the pass, last for what a local run does with a workflow change._
