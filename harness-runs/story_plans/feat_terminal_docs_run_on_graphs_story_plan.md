# Story: A docs catalog run typed in a terminal walks the headless run's graphs

## Context

A docs catalog run started with `/devscene:branch-start-docs-autonomous` follows a long instruction document today, while a headless run does the same work from two graphs and the flow host's code. This story makes the terminal run walk those graphs too. Its session starts the agents it is told to start, hands back what they return, and talks to the user. Everything else is the flow host's.

**How it works.** The session calls the main checkout's `flow-walker.sh`. Each call runs the docs engine's own code in one process until it needs an agent or an answer, or until the run ends. It then saves its place, prints the next action and exits. No process outlives a call, and no other agent session is started. The next call continues the saved walk with the agents' returns. A run typed again starts as a headless relaunch does: from the files on disk, with a new screen.

**What binds every task.**

- A headless run behaves exactly as before. Every terminal-only behaviour sits behind an optional value that the run driver never passes.
- Prompts, documents, ticks, records and commits come from the same functions on both routes.
- The user works in the same checkout. A change the run did not make is neither discarded nor committed, apart from an edit of the checklist, which is screened first.
- The task flow and the user-review fix flow stay as they are. The new parts take a set of agents as readily as one, because later branches reuse them.
- There is no fallback to the old way and no setting for it.

**Ship order.** The flow host ships before `cli`, although `cli` comes first in the configured layers: the script's new verbs hand off to a command that must exist. A flow-host documentation task and the run-report task follow `cli`, because they cite a section that moves there. The catch-all layer is last.

**Top risks:** The two routes could come apart without anyone noticing, so Task 10 drives one checklist through both and compares prompts, files and commits. A user's own edit could be put back or swept into a commit in the main checkout, which Tasks 5 and 6 prevent and Task 11 proves with planted edits. A call killed between an agent's return and its commit could lose or repeat work, which Task 11 covers at every step and in both directions between a session and a headless run.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_docs_run_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Read an agent's return out of an `Agent` tool result _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Keep a terminal run's place between two calls _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Hand agents out to a session and replay their results _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Let the setup row and the documents row stop for an agent and go on _(layer: devscene-flow-host)_ _(points: 20)_
5. [ ] **Task 5** — Protect the user's own changes in a terminal docs run _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Keep the end-of-run fixes apart from the user's changes _(layer: devscene-flow-host)_ _(points: 15)_
7. [ ] **Task 7** — Continue a docs drive in the engine and share the drive's end _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Ask a park in the terminal and archive its answer _(layer: devscene-flow-host)_ _(points: 10)_
9. [ ] **Task 9** — Add the `run` and `returned` verbs to `devscene-flow-walker` _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Hold a terminal run equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Prove interruptions, takeovers and the user's changes _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Hand the two verbs off in `flow-walker.sh` _(layer: cli)_ _(points: 15)_
13. [ ] **Task 13** — Bring the shipped graphs and READMEs in line _(layer: cli)_ _(points: 15)_
14. [ ] **Task 22** — Let the plugin corpus checks admit the moved commit rules and the cut docs flow _(layer: cli)_ _(points: 10)_
15. [ ] **Task 14** — Document the terminal run in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [ ] **Task 15** — Correct who writes the docs run's records in the run-report docstrings _(layer: devscene-run-report)_ _(points: 5)_
17. [ ] **Task 16** — Add the shared terminal-walk module and move the commit rules out of the docs flow _(layer: plugin)_ _(points: 15)_
18. [ ] **Task 17** — Cut the docs flow's instructions down to the session's part and the prompts _(layer: plugin)_ _(points: 20)_
19. [ ] **Task 18** — Take the docs engine out of the screen's session steps and update the flow document _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 19** — Update this repository's own copies of the shipped scripts _(layer: general)_ _(points: 5)_
21. [ ] **Task 20** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
22. [ ] **Task 21** — Document how a docs catalog run typed in a terminal runs _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own."* and *"The documentation says how a docs catalog run typed in a terminal runs, and that it gets the end-of-run checks."*

**Derivation entry A — files naming the docs flow, its graphs or its checklist format (command).** Re-run verbatim:

```
git grep -lE 'docs_orchestration_instructions_autonomous|branch-start-docs-autonomous|docs_catalog_setup|docs_catalog_documents|Checklist entry format' -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md 'harness-runs/*/README.md' README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ':(exclude,glob)docs/*-research/**' ':(exclude)docs/scene-integration-layer-research'
```

**Derivation entry B — files that speak of a terminal together with the docs catalog run, the end-of-run checks or the walker (command).** Re-run verbatim:

```
git grep -lE --all-match -e 'terminal' -e 'docs catalog|end-of-run check|endOfRunChecks|flow-walker\.sh' -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md 'harness-runs/*/README.md' README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ':(exclude,glob)docs/*-research/**'
```

**Derivation entry C — conventions documents that say how the walker command reaches a walk (command).** Re-run verbatim:

```
git grep -lF 'The command reaches the walk only through' -- .claude/context
```

**Derivation entry D — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it names the docs catalog run, its instruction file, or a session doing the steps of that run.

**Closure invariant:** every site any derivation entry reaches appears as a row below. The dated research folders under `docs/` are left out of entries A and B because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` (the whole loop, `## Checklist entry format (parse contract)`, `## Commit mechanics (single source of truth)`) | — | A | `change` | Task 16 moves the commit rules out; Task 17 rewrites the rest |
| 2 | `plugin/commands/branch-start-docs-autonomous.md` (`## Context`, `## Steps`) | — | A | `change` | Task 17 |
| 3 | `plugin/agents/docs-reviewer.md` (`## Invocation contract`, "step 2") | — | A | `change` | Task 17 |
| 4 | `plugin/agents/docs-writer.md` (`## Invocation contract`, "once per checklist entry") | — | A | `change` | Task 17 |
| 5 | `plugin/instructions/dispatch_discipline_instructions.md` (`## Commit mechanics`, `## Write point — once per phase, never per dispatch`) | — | A | `change` | Task 16 |
| 6 | `plugin/instructions/docs_phase_instructions.md` (`## Commit mechanics`) | — | A | `change` | Task 16 |
| 7 | `plugin/instructions/improvement_observations_instructions.md` (`## Commit mechanics`) | — | A | `change` | Task 16 |
| 8 | `plugin/instructions/terminal_walk.md` (new) | — | B, once created | `change` | Task 16 creates it |
| 9 | `plugin/docs/AUTONOMOUS_FLOW.md` (the documentation-engine rows and paragraph) | — | A, B | `change` | Task 18 |
| 10 | `plugin/commands/branch-start-plan-autonomous.md` | — | B | `no-change` | the task flow, which this branch leaves as it is |
| 11 | `plugin/commands/branch-start-plan-semi-autonomous.md` | — | B | `no-change` | semi-autonomous planning, which this branch leaves as it is |
| 12 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | B | `no-change` | the task flow |
| 13 | `plugin/instructions/task_plan_writing_instructions_core.md` | — | B | `no-change` | the planning loop's own verbs, which stay |
| 14 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` | — | B | `no-change` | the user-review fix flow |
| 15 | `cli/templates/scripts/flow-walker.sh` (`USAGE`, `OUTPUT`, `EXIT CODES`, `HAND-OFF`) | template | B | `change` | Task 12 |
| 16 | `cli/templates/scripts/lib/harness-run-lib.sh` (the `MIRROR OF` note on the checklist format; `JURISDICTION`) | template | A, B | `change` | Task 12 |
| 17 | `scripts/lib/harness-run-lib.sh` | self-adopted | A, B | `change` | Task 19 |
| 18 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json` (`description`) | template | A, B | `change` | Task 13 |
| 19 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json` (`description`) | template | A, B | `change` | Task 13 |
| 20 | `scripts/flows/docs_catalog_setup.graph.json` | self-adopted | A, B | `change` | Task 19 |
| 21 | `scripts/flows/docs_catalog_documents.graph.json` | self-adopted | A, B | `change` | Task 19 |
| 22 | `cli/templates/scripts/flows/task_plan_writing.graph.json` | template | B | `no-change` | the planning graph; its terminal reader is unchanged |
| 23 | `scripts/flows/task_plan_writing.graph.json` | self-adopted | B | `no-change` | as row 22 |
| 24 | `cli/templates/scripts/README.md` (the flow walker and the two docs graphs) | — | A | `change` | Task 13 |
| 25 | `cli/templates/state-dir/docs_catalog/README.md` ("In a run started from a terminal, that session writes every document") | — | B | `change` | Task 13 |
| 26 | `cli/templates/state-dir/run_summaries/README.md` ("by the session itself in a flow started from a terminal") | template | B | `change` | Task 13 |
| 27 | `harness-runs/run_summaries/README.md` | self-adopted | B | `change` | Task 19 |
| 28 | `cli/templates/scripts/autonomous-watcher.sh` | template | A, B | `no-change` | it names the instruction file the driver needs, which stays at its path, and says a terminal flow never reaches the watcher, which stays true |
| 29 | `scripts/autonomous-watcher.sh` | self-adopted | A, B | `no-change` | as row 28 |
| 30 | `cli/templates/scripts/remote-run.sh` | template | B | `no-change` | speaks of remote runs only |
| 31 | `cli/templates/scripts/run-summary.sh` (who calls `write-docs` and `put-back`) | template | B | `change` | Task 13 |
| 32 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile, which a terminal session does not load |
| 33 | `cli/README.md` | — | A | `no-change` | names the graphs as shipped files only |
| 34 | `devscene-flow-host/README.md` (`## The command line`, `## The executor`, `## What it reads, answers and keeps`) | — | A, B | `change` | Task 14 |
| 35 | `docs/instruction-files.md` (`## 1. Who cites each shared module`, `### The docs-catalog loop`, `## 8. The prompt-injection screen`) | — | A, B | `change` | Task 20 |
| 36 | `docs/config.md` (`endOfRunChecks`, "a flow started from a terminal gets none") | — | B | `change` | Task 21 |
| 37 | `docs/watcher.md` ("A flow started from a terminal never uses the driver", the script table) | — | A, B | `change` | Task 21 |
| 38 | `docs/cli.md` (§6, who runs `flow-walker.sh`, the screen script and `run-summary.sh`) | — | B | `change` | Task 21 |
| 39 | `docs/flow-graph-walker.md` (a new dated decision; earlier entries keep their text) | — | A, B | `change` | Task 21 |
| 40 | `docs/remote-execution.md` | — | B | `no-change` | speaks of jobs, which this branch leaves as they are |
| 41 | `docs/development.md` | — | A, B | `no-change` | names the graphs in a validation command that still runs |
| 42 | `docs/outer-loop-verification.md` | — | A | `no-change` | a dated record of a measured run |
| 43 | `docs/sandbox-verification.md` | — | B | `no-change` | dated measurements |
| 44 | `docs/sandbox-record.md` (residual 19, the plain form's caller and the citation of the commit rules) | — | A | `change` | Task 20 |
| 45 | `docs/retrieval.md` | — | A | `no-change` | names the flow only as a dispatcher of the two docs agents, which stays true |
| 46 | `docs/retrieval-eval-results.md` | — | B | `no-change` | dated results |
| 47 | `docs/converging-plan-reviews.md` | — | B | `no-change` | about the planning loops |
| 48 | `schemas/README.md` | — | A | `no-change` | names the graphs as validated files only |
| 49 | `schemas/devscene.config.schema.json` | — | B | `no-change` | `endOfRunChecks` is described with no statement about who applies it in a terminal |
| 50 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for the dated record of row 42 |
| 51 | `README.md` | — | B | `no-change` | its terminal sentence is about the unattended sandbox |
| 52 | `.claude/context/plugin.md` (`## Cores, forks and the single-owner rule`, the commit-step bullet) | — | A | `no-change` | a conventions document; the falsified sentence goes to `corpus_staleness` |
| 53 | `.claude/context/conventions.md` | — | B | `no-change` | a conventions document; nothing it states is falsified |
| 54 | `.claude/context/devscene-flow-host.md` ("The command reaches the walk only through …") | — | C | `no-change` | a conventions document; the falsified sentences, this one and the list of facts `run_engine` alone sets on `EngineRequest`, go to `corpus_staleness` |
| 55 | `scripts/flow-walker.sh` | self-adopted | B | `change` | Task 19 |
| 56 | `scripts/run-summary.sh` | self-adopted | B | `change` | Task 19 |
| 57 | `scripts/remote-run.sh` | self-adopted | B | `no-change` | as row 30 |
