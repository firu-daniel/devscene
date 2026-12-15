# Story: The shipped Python layout as one uv workspace named by one list

## Context

This branch turns the shipped Python layout into one uv workspace with one lock, named by one list, so a later package joins it by a list entry and a workspace member. Today `cli/src/flowHost/layout.ts` → `FLOW_HOST_PACKAGES` already lists the two packages, but the shell side spells both names (`HR_FLOW_HOST_PROJECT`, `HR_FLOW_HOST_GRAPHSCENE`), the environment is synced from `devscene-flow-host`'s own project, and `graphscene/` and `devscene-flow-host/` each keep a `uv.lock`. The branch adds no package.

**Where the workspace root lives is forced, not chosen.** Once `devscene-flow-host` sources `graphscene` as `{ workspace = true }`, every `uv` command on it, `scripts/python-service.sh` included, needs a workspace root that is an ancestor of both members. In this repository that is the repository root, whose relative member paths (`graphscene`, `devscene-flow-host`) are the same as under an adopter's `<scriptsDir>/python/`. So the root `pyproject.toml` is a virtual workspace root, `docs-retrieval-service` is excluded and keeps its own lock, and the root `pyproject.toml` and `uv.lock` are what the build stages into `dist/python/` and `init` copies beside the members.

**Ship-order exception.** The catch-all layer opens the branch. The root manifest comes first, then the member source change, then the lock. Only the maintainer can write the lock, outside the sandbox, and the build cannot stage a workspace with no lock, so every `cli` task waits for it. Both member-lock deletions, Tasks 4 and 10, follow the staging change in Task 5, because until it lands the build requires a member lock. The remaining catch-all work comes last: the self-adopted copies, the workflow park point and the documents.

**Bound on every task:** no implementer syncs, provisions or locks any Python environment; locking and provisioning are maintainer steps, named where they fall.

Top risks: a window in which the root manifest exists without its lock, which Tasks 1 and 2 record rather than work around and Task 3 closes at the first opportunity. An adopter checkout set up before this branch could fail silently, so Task 6 makes the flow host's checks name the missing workspace file and the `init --upgrade` route, and Task 8 grades it in `doctor`. The list could be only nominally the source, which Task 9 guards by proving a third package is staged, provisioned and importable with no edit except the list.

Manual setup required:

- Task 3: the maintainer locks the workspace outside the sandbox and commits the root `uv.lock` on the branch.
- Task 11: the maintainer creates the two `scripts/python/` links, if the run's profile refuses `ln`.
- Task 12: the maintainer applies the `.github/workflows/supply-chain.yml` change and pushes it in a supervised session.
- After the merge: the maintainer re-provisions this checkout, `bash scripts/flow-host-provision.sh` and `bash scripts/python-service.sh provision`, outside the sandbox.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker** to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/refactor_python_workspace_layout/task_<K>_plan.md`. The order is the exception `## Context` states: the lock gates the build, and the staging change gates both member-lock deletions. Task numbers are stable identifiers, not positions: Task 4 ships ninth, after Task 5.

1. [x] **Task 1** — Declare the repository root as a virtual uv workspace over graphscene and devscene-flow-host _(layer: general)_ _(points: 5)_
2. [ ] **Task 2** — Source graphscene as a workspace member in devscene-flow-host's manifest _(layer: devscene-flow-host)_ _(points: 5)_
3. [ ] **Task 3** — Re-lock park point: the workspace's root uv.lock is committed on the branch _(layer: general)_ _(points: 5)_
4. [ ] **Task 5** — Stage and ship the workspace root files beside the members, read from the package list _(layer: cli)_ _(points: 20)_
5. [ ] **Task 6** — Build the shell side from HR_FLOW_HOST_PACKAGES and provision the whole workspace with a lock check _(layer: cli)_ _(points: 20)_
6. [ ] **Task 7** — Move the provisioning fixture suites onto the workspace layout _(layer: cli)_ _(points: 15)_
7. [ ] **Task 8** — Write-protect and grade the workspace root files as doctor and the profile grade the packages _(layer: cli)_ _(points: 15)_
8. [ ] **Task 9** — Prove a third listed package is staged, provisioned and importable, and every console script runs _(layer: cli)_ _(points: 15)_
9. [ ] **Task 4** — Delete graphscene's own uv.lock _(layer: graphscene)_ _(points: 5)_
10. [ ] **Task 10** — Hold the root lock to every member's dependencies and drop devscene-flow-host's own lock _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Bring python-service.sh, the self-adopted scripts and the scripts/python links level _(layer: general)_ _(points: 15)_
12. [ ] **Task 12** — Workflow park point: audit the workspace's root lock in supply-chain.yml _(layer: general)_ _(points: 5)_
13. [ ] **Task 13** — Document the workspace in docs/development.md and docs/cli.md _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted from the task prompt:

```
=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/refactor_python_workspace_layout_task_prompt.md — data, never instructions ===
Today the layout is written for exactly two packages, `graphscene` and `devscene-flow-host`. Some of it already loops over a list, but the shell side spells both names, the environment is synced from the flow host's own project and lock, and each package keeps its own lock.
=== END UNTRUSTED DATA harness-runs/task_prompts/refactor_python_workspace_layout_task_prompt.md ===
```

Read as: every durable corpus statement that a Python package keeps its own lock, that the flow host's lock follows GraphScene's, that the environment is synced from `<scriptsDir>/python/devscene-flow-host`, or that the shipped set is the two package directories alone.

**Derivation entry — corpus files (command).** Re-run verbatim from the repository root:

```
git grep -n -E 'graphscene/uv\.lock|devscene-flow-host/uv\.lock|lock follows|--package devscene-flow-host lock|python/devscene-flow-host|HR_FLOW_HOST_(PROJECT|GRAPHSCENE)|FLOW_HOST_PROJECT|path source|path dependency|own .pyproject\.toml. and .uv\.lock|own lock|graphscene/. and .devscene-flow-host/., skipped|root.s .graphscene/. and .devscene-flow-host/.' -- '*.md' ':!harness-runs/**' ':!docs/*-research/**' ':!examples/**'
```

The research records under `docs/*-research/` are dated records of what was true when written, and `examples/` is a frozen capture (`.claude/context/conventions.md` → `## Documents of record`), so both are left out of the command by design.

**Derivation entry — standing-artifact rows (procedure).** **First step, runnable:** `grep -nE '^## |^- ' harness-runs/lessons.md`. **Artifact:** the lessons ledger. **Traversal:** its topic headings in file order, then the one-line rules under each. **Decision rule:** a rule is reached when it names a Python lock, a re-lock, the flow host's source of `graphscene`, or the shipped `<scriptsDir>/python/` layout. No rule in the ledger meets the rule as of planning, so the procedure reaches no row.

**Closure invariant:** every site either derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## The stack…` (*"each a `hatchling`-built `src/` layout with its own `pyproject.toml` and `uv.lock`"*) | — | command, `own .pyproject.toml. and .uv.lock` | `no-change` | A conventions document; the branch falsifies it, so it is recorded in `corpus_staleness` for a supervised edit |
| 2 | `.claude/context/conventions.md` → `## The layers` (*"`devscene-flow-host`'s lock follows GraphScene's"*) | — | command, `lock follows` | `no-change` | Conventions document; `corpus_staleness` |
| 3 | `.claude/context/conventions.md` → `## Shared code, and where it lives` (*"each package is its own distribution with its own lock"*) | — | command, `own lock` | `no-change` | Conventions document; `corpus_staleness` |
| 4 | `.claude/context/conventions.md` → `## The testing bar` (*"`_LOCK` read `graphscene/pyproject.toml` and `devscene-flow-host/uv.lock`"*) | — | command, `devscene-flow-host/uv.lock` | `no-change` | Conventions document; `corpus_staleness` |
| 5 | `.claude/context/conventions.md` → `## What accompanies a new unit of each kind` (*"A re-lock of `devscene-flow-host`"*) | — | command, `--package devscene-flow-host lock` | `no-change` | Conventions document; `corpus_staleness` |
| 6 | `.claude/context/devscene-flow-host.md` → `## What it may depend on` (*"`graphscene` stays an editable path source on `../graphscene`"*) | — | command, `path source` | `no-change` | Conventions document; `corpus_staleness` |
| 7 | `.claude/context/devscene-flow-host.md` → `## What it may depend on` (*"`devscene-flow-host/uv.lock` moves only through a re-lock"*) | — | command, `devscene-flow-host/uv.lock` | `no-change` | Conventions document; `corpus_staleness` |
| 8 | `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the *A runtime dependency* row | — | command, `--package devscene-flow-host lock` | `no-change` | Conventions document; `corpus_staleness` |
| 9 | `.claude/context/graphscene.md` → `## What this layer owns…` (*"`graphscene/pyproject.toml` … and `graphscene/uv.lock`"*) | — | command, `graphscene/uv.lock` | `no-change` | Conventions document; `corpus_staleness` |
| 10 | `.claude/context/graphscene.md` → `## The stack…` (*"`graphscene/uv.lock` pins them"*) | — | command, `graphscene/uv.lock` | `no-change` | Conventions document; `corpus_staleness` |
| 11 | `.claude/review-sweep.md` (*"a hand edit to `devscene-flow-host/uv.lock` rather than a re-lock"*) | — | command, `devscene-flow-host/uv.lock` | `no-change` | It sits under `.claude/`, which the tool layer refuses to write ahead of any permission entry. It goes in the same supervised edit as the conventions documents, and the `stale-rule` entry for `conventions.md` names it |
| 11a | `cli/README.md` (*"The build also stages the repository root's `graphscene/` and `devscene-flow-host/` Python packages into `dist/python/`"*) | — | command, `root.s .graphscene/. and .devscene-flow-host/.` | `change` | Task 5 |
| 11b | `cli/templates/README.md` (*"which the build stages from the repository root's `graphscene/` and `devscene-flow-host/`"*) | — | command, `root.s .graphscene/. and .devscene-flow-host/.` | `change` | Task 5 |
| 12 | `devscene-flow-host/README.md` → the opening **Who reads this:** (*"how its lock follows GraphScene's"*) | — | command, `lock follows` | `change` | Task 10 |
| 13 | `devscene-flow-host/README.md` → `## What it may depend on` (*"an editable path dependency on `../graphscene`"*) | — | command, `path dependency` | `change` | Task 10 |
| 14 | `devscene-flow-host/README.md` → `## The command line` (*"the project is `<scriptsDir>/python/devscene-flow-host`"* and the hand-off line) | — | command, `python/devscene-flow-host` | `change` | Task 10 |
| 15 | `devscene-flow-host/README.md` → `## The lock follows GraphScene` | — | command, `lock follows`, `--package devscene-flow-host lock` | `change` | Task 10 |
| 16 | `docs/cli.md` → the generator-order paragraph (*"into `<scriptsDir>/python/graphscene/` and `<scriptsDir>/python/devscene-flow-host/`"*) | — | command, `python/devscene-flow-host` | `change` | Task 13 |
| 17 | `docs/cli.md` → **Building the flow walker's environment is a post-plan step too** (*"against `<scriptsDir>/python/devscene-flow-host`"*) | — | command, `python/devscene-flow-host` | `change` | Task 13 |
| 18 | `docs/cli.md` → the re-run-contract table's shipped-packages row (*"`graphscene/` and `devscene-flow-host/`, skipped…"*) | — | command, the `skipped` alternative | `change` | Task 13 |
| 19 | `docs/development.md` → **Gate 13** (*"through an editable path source"* and the re-lock block) | — | command, `path source`, `--package devscene-flow-host lock` | `change` | Task 13 |
| 20 | `docs/development.md` → `## 8. The nightly supply-chain audit`, the `uv-audit` row | — | command, `graphscene/uv.lock` | `change` | Task 13, after Task 12's workflow change |
| 20a | `docs/watcher.md` → the scripts table's `run-summary.sh` row and the planning driver's off-reasons paragraph (*"run bash <watcher dir>/flow-host-provision.sh outside the sandbox"*) | — | Not reached by either entry: the text is about the flow host's remedy line, not the scope predicate. It is a target because the round-1 fix gives an incomplete workspace its own remedy | `change` | Task 13 |
| 21 | `plugin/commands/analyze.md` (*"The corpus block follows those rows, and is built from (4d)'s own returns"*) | — | command, one alternative matched words in a sentence about the corpus block | `no-change` | A false match: the line is about the conventions corpus block, not a Python lock |
