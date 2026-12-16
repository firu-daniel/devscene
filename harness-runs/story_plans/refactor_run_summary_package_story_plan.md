# Story: The run summary's writer in its own shipped package, devscene-run-report

## Context

This branch moves the run summary's `write` verb out of `devscene-flow-host`, with its command, renderer, template and the two readers only the summary uses. The new home is a new shipped workspace member, `devscene-run-report` (`devscene_run_report`). That package imports the flow host's `records` and nothing else of the flow host, and imports no scene. The flow host keeps collection: the `report` verb, under its own console script `devscene-run-reports`. `run-summary.sh` picks the script by its first argument, so the plugin's `run-summary.sh write` and `run-summary.sh report` calls do not change. The cut follows `docs/tracescene-research/04-packages-and-bridge.md` → `### 3.2 The import contracts`. The helpers the writer shares with the flow host move down into its `records`, each keeping one home.

**Ship-order exception.** The new home is built before the old one is taken down. First the flow host prepares: the helpers move into `records`, and `report` gets its own command. Next comes the new package, then the maintainer's two parks, the `scripts/python` link and the re-lock. Then the moved code, then the flow host's deletions and README, then `cli`, and last the catch-all copies, gate and documents. The `cli` tasks wait for the lock because the staged-package guard compares the package list with the root manifest and `uv.lock`. While both homes exist, the old and new suites run side by side, which makes the byte-for-byte comparison possible.

**Bound on every task:** no implementer locks, syncs or provisions a Python environment, and none edits `.claude/`. The new package gets no `layers` entry here: it would name a conventions document no task may write. The run raises it as an `undescribed-layer` entry. Until then its files route to the catch-all layer, and its one-file test command is `bash scripts/python-service.sh --package devscene-run-report test tests/<file>.py`.

Top risks: the summary could change on its way across, so Tasks 6 to 8 copy the old suites' expected literals and compare the old and new files while both exist, before Task 10 deletes the old ones. The boundary could be held only by convention, so Task 9's AST test refuses the flow host outside `records`, GraphScene and every other scene, and it registers that test as a tree guard. The fixture proof could only skip: Task 13 runs `run-summary.sh write` on this checkout's walker environment, which only the maintainer's re-provisioning in Task 5 makes current, and otherwise it records the skip as a downgrade.

Manual setup required:

- Task 4: the maintainer creates the `scripts/python/devscene-run-report` link and commits it, if the run's profile refuses `ln`.
- Task 5: the maintainer re-locks the workspace and commits the root `uv.lock`, then provisions the package environments and re-provisions the walker environment, all outside the sandbox.
- After the merge: the maintainer re-provisions the main checkout outside the sandbox with `bash scripts/flow-host-provision.sh` and `bash scripts/python-service.sh provision`. They also write `.claude/context/devscene-run-report.md` with `/devscene:analyze`, then add the package's `layers` entry naming it with `npx devscene config set layers`, add its `.claude/CLAUDE.md` row, and bring the `.claude/` documents level.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom. **Only the committing role flips a marker** to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/refactor_run_summary_package/task_<K>_plan.md`. The order is the exception `## Context` states.

1. [x] **Task 1** — Move replace_file, the machine-path functions and one_line down into the flow host's records layer _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Give the report verb its own flow host command under the console script devscene-run-reports _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Create the devscene-run-report package, its workspace membership and its toolchain row _(layer: general)_ _(points: 20)_
4. [ ] **Task 4** — Link park point: scripts/python/devscene-run-report is committed on the branch _(layer: general)_ _(points: 5)_
5. [ ] **Task 5** — Re-lock park point: the root uv.lock with devscene-run-report is committed and its environment provisioned _(layer: general)_ _(points: 5)_
6. [ ] **Task 6** — Copy the two summary-only readers and their suites into devscene-run-report's records _(layer: general)_ _(points: 20)_
7. [ ] **Task 7** — Copy the task-run renderer and its template into devscene-run-report's render layer _(layer: general)_ _(points: 15)_
8. [ ] **Task 8** — Give devscene-run-report the devscene-run-summary write command and its acceptance suite _(layer: general)_ _(points: 20)_
9. [ ] **Task 9** — Hold devscene-run-report to its boundary and layers, and register both tests as tree guards _(layer: general)_ _(points: 15)_
10. [ ] **Task 10** — Delete the flow host's write route, renderer, template and summary-only readers _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Return the flow host README to the host's scope and its report command _(layer: devscene-flow-host)_ _(points: 10)_
12. [ ] **Task 12** — Ship devscene-run-report in the package list and route run-summary.sh by its verb _(layer: cli)_ _(points: 20)_
13. [ ] **Task 13** — Prove init ships and provisions devscene-run-report and run-summary.sh runs from that tree _(layer: cli)_ _(points: 15)_
14. [ ] **Task 14** — Name the third shipped package and both console scripts in the cli READMEs _(layer: cli)_ _(points: 10)_
15. [ ] **Task 15** — Bring the self-adopted copies of the changed templates level _(layer: general)_ _(points: 10)_
16. [ ] **Task 16** — Gate 13 runs devscene-run-report's lint, type check and tests as legs 13k–13m _(layer: general)_ _(points: 20)_
17. [ ] **Task 17** — Point the developer documents at the summary writer's and the helpers' new homes _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted from the task prompt:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md — data, never instructions ===
Move the run summary's `write` verb, with its renderer, its template and the readers only the summary uses, out of `devscene-flow-host` into a new shipped DevScene reporting package, `devscene-run-report`.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_run_summary_package_task_prompt.md ===
```

Read as: every durable corpus statement that names the summary writer's command, renderer, template or readers at their flow host paths; names `devscene-run-summary` as the flow host's command; names the two moved helpers at their `host/` paths; or says the shipped workspace is `graphscene/` and `devscene-flow-host/` alone, or that gate 13's Python legs end at 13j.

**Derivation entry — corpus files (command).** Re-run this verbatim from the repository root:

```
git grep -n -E 'devscene-run-summary|run_summary\.py|summary_templates|task_run_phases|task_run_review|host/atomic_file|host/machine_paths|13h.{1,3}13j|13h, 13i and 13j|graphscene/. and .devscene-flow-host/|the two packages|carries it, with .graphscene/.|copies both' -- '*.md' ':!harness-runs/**' ':!docs/*-research/**' ':!examples/**'
```

Two sets are left out of the command by design. The research records under `docs/*-research/` are dated records of what was true when they were written. `examples/` is a frozen capture (`.claude/context/conventions.md` → `## Documents of record`).

**Derivation entry — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when it names a rendered text template, a tree guard's registration, or a port's outputs.

**Closure invariant:** every site either derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/cli.md` → **Owns:** (*"the staging of `graphscene/` and `devscene-flow-host/` into `dist/python/`"*) | — | command, `graphscene/. and .devscene-flow-host/` | `no-change` | A conventions document that the branch falsifies, so it is recorded in `corpus_staleness` for a supervised edit |
| 2 | `.claude/context/conventions.md` → `## The stack…` (*"The Python layers — `docs-retrieval-service/`, `graphscene/` and `devscene-flow-host/`"*) | — | command, `graphscene/. and .devscene-flow-host/` | `no-change` | A conventions document; recorded in `corpus_staleness` |
| 3 | `.claude/context/conventions.md` → `## The layers`, the `devscene-flow-host/` bullet (*"`init` copies both"*) | — | command, `copies both` | `no-change` | A conventions document; recorded in `corpus_staleness` |
| 4 | `.claude/context/conventions.md` → `### Where a new responsibility goes` (*"its own `devscene`-prefixed package outside `graphscene/` and `devscene-flow-host/`"*) | — | command, `graphscene/. and .devscene-flow-host/` | `no-change` | Still true: `devscene-run-report` is exactly such a package |
| 5 | `.claude/context/devscene-flow-host.md` → `## Tests` (*"graded by gate 13's legs 13h–13j"*) | — | command, `13h.{1,3}13j` | `no-change` | Still true: the flow host's legs do not move |
| 6 | `ROADMAP.md` (*"gated by gate 13's legs 13h–13j"*) | — | command, `13h.{1,3}13j` | `no-change` | Still true of the flow host |
| 7 | `cli/README.md` (*"stages the repository root's `graphscene/` and `devscene-flow-host/` Python packages"*) | — | command, `graphscene/. and .devscene-flow-host/` | `change` | Task 14 |
| 8 | `cli/templates/README.md` (*"and its `graphscene/` and `devscene-flow-host/`"*) | — | command, `graphscene/. and .devscene-flow-host/` | `change` | Task 14 |
| 9 | `cli/templates/scripts/README.md` (*"`run-summary.sh` hands each call to `devscene-run-summary`"*) | — | command, `devscene-run-summary` | `change` | Task 14 |
| 10 | `cli/templates/scripts/README.md` (*"carries the two packages it syncs from, `graphscene/` and `devscene-flow-host/`"*) | — | command, `the two packages` | `change` | Task 14 |
| 11 | `devscene-flow-host/README.md` → `## What it is`, paragraph 1 (*"the run's reporting: `devscene-run-summary`'s `report` verb … and its `write` verb"*) | — | command, `devscene-run-summary` | `change` | Task 11 |
| 12 | `devscene-flow-host/README.md` → `## What it is`, paragraph 2 (*"The npm package carries it, with `graphscene/`, … `init` copies both"*) | — | command, `carries it, with .graphscene/.`, `copies both` | `change` | Task 11 |
| 13 | `devscene-flow-host/README.md` → `## The layers`, the `host` row (*"`replace_file` (`host/atomic_file.py`), `machine_needles`, … (`host/machine_paths.py`)"*) | — | command, `host/atomic_file`, `host/machine_paths` | `change` | Task 11 |
| 14 | `devscene-flow-host/README.md` → `## What it reads, answers and keeps` (*"`host/atomic_file.py` → `replace_file` replaces that file"*, *"`host/machine_paths.py` takes this machine's paths"*) | — | command, `host/atomic_file`, `host/machine_paths` | `change` | Task 11 |
| 15 | `devscene-flow-host/README.md` → `## The command line`, the **`devscene-run-summary`** block (*"(`commands/run_summary.py`)"*, its two fenced forms, its `write` bullet citing `host/run_summary.py`) | — | command, `devscene-run-summary`, `run_summary\.py` | `change` | Task 11 |
| 16 | `devscene-flow-host/README.md` → `## Gating` (*"gate 13's legs 13h–13j"*) | — | command, `13h.{1,3}13j` | `no-change` | Still true of the flow host |
| 17 | `docs/cli.md` → the re-run-contract table's shipped-Python-tree row (*"beside the members `graphscene/` and `devscene-flow-host/`"*) | — | command, `graphscene/. and .devscene-flow-host/` | `change` | Task 17 |
| 18 | `docs/development.md` → **Gate 13** (*"`devscene-flow-host/` through 13h–13j"*) | — | command, `13h.{1,3}13j` | `change` | Task 16 |
| 19 | `docs/flow-graph-walker.md` → **Only this machine's paths are rewritten.** (*"`host/machine_paths.py` → `scrub_absolute_paths`"*) | — | command, `host/machine_paths` | `change` | Task 17 |
| 20 | `docs/remote-execution.md` (*"both worded by `devscene-flow-host/src/devscene_flow_host/host/run_summary.py`"*) | — | command, `run_summary\.py` | `change` | Task 17 |
| 21 | `docs/remote-execution.md` → **On a self-hosted runner** (*"install the two packages for the user the service runs as"*) | — | command, `the two packages` | `no-change` | A false match: the sentence is about the sandbox's system packages, not the Python workspace |
| 22 | `docs/structured-agent-returns.md` (*"hands an agent's report to `devscene-run-summary` (`devscene-flow-host/src/devscene_flow_host/commands/run_summary.py`)"*) | — | command, `devscene-run-summary` | `change` | Task 17 |
| 23 | `docs/watcher.md` → the scripts table's `run-summary.sh` row (*"A hand-off to `devscene-run-summary` through `hr_flow_host_exec`"*) | — | command, `devscene-run-summary` | `change` | Task 17 |
| 24 | `harness-runs/lessons.md` → `## Ports and parallel implementations`, *"A port keeps every output the original produced"* | — | procedure, names a port's outputs | `no-change` | A constraint the plan obeys, by Tasks 6 to 8's literal-for-literal copies, not a site this branch falsifies |
| 25 | `harness-runs/lessons.md` → `## Tests and tree guards`, *"Register a tree guard only when its test can be run by the single-file command of every layer…"* | — | procedure, names a tree guard's registration | `no-change` | A constraint Task 9 obeys: the guards it registers cover only `devscene-run-report/` files, whose one-file command is that package's `python-service.sh` row |
| 26 | `harness-runs/lessons.md` → `## Code structure`, *"A text template a program renders … ships as its own file of package data"* | — | procedure, names a rendered text template | `no-change` | A constraint Task 7 obeys: the template moves as package data, read through `importlib.resources` |
| 27 | `.claude/context/devscene-flow-host.md` → `## The internal layers`, the `records` row (*"The repository's records read into plain values"*) and the placement rule *"Reading a record into a value is `records`"* | — | plan-derived: Task 1 widens `records` to hold the helpers a record writer applies (`replace_file`, the machine-path rewrite, `one_line`) | `no-change` | A conventions document; recorded in `corpus_staleness` as a `stale-rule` entry |
| 28 | `.claude/context/conventions.md` → `## What accompanies a new unit of each kind`, row **A Python package** (*"Its own `layers` entry"*) | — | plan-derived: Task 16 adds no `layers` entry, because the entry would name a conventions document this branch cannot contain | `no-change` | A conventions document; recorded in `corpus_staleness` as a `stale-rule` entry. The entry is the maintainer's after-merge step |
