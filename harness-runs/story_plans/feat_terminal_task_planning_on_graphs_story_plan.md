# Story: A task run typed in a terminal walks the headless run's graphs up to its committed plan

## Context

A task run started with `/devscene:branch-start-plan-autonomous` follows long instruction documents today: its session writes the ledger, screens the task prompt, builds every prompt and makes the commits. A headless run does the same from two graphs and the flow host's code. This story moves the typed run's start and planning onto those graphs. Its session starts the agents it is told to start, hands back what they return, and talks to the user. Once the plan is committed, the same session goes on with implementation from its instructions, as today.

**How it works.** `feat_terminal_docs_run_on_graphs` built the mechanism for a docs catalog run, and this story reuses it. The session calls the main checkout's `flow-walker.sh`. Each call runs the flow host until it needs agents or an answer, or until the plan is committed, prints one action and exits. The next call goes on with what the agents returned.

**What binds every task.**

- A headless run and a docs catalog run behave exactly as before. Whatever is new sits behind a value only a typed task run passes.
- Prompts, plans, ledger marks, records and commits come from the same functions on both routes. Two differences stay: a typed run leaves the interactive-test entry open, and its session writes the improvement observations at the end.
- The user works in the same checkout. A change the run did not make is neither discarded nor committed, apart from an edit of the task prompt, which is screened first.
- Semi-autonomous planning keeps walking its graph with `start`, `next` and `current`. The user-review fix flow stays as it is.
- There is no fallback to the old way and no setting for it.

**Ship order.** The flow host ships before `cli`, although `cli` comes first in the configured layers, because the shipped script describes a command that must exist. The flow host's README follows `cli`, whose header it cites. The checks over the plugin's text are loosened before the plugin tasks cut that text. The catch-all layer is last.

**Top risks:** The user's own edit of a plan file could be swept into a round's commit, which Task 3 prevents and Task 10 proves with planted edits. The two routes could come apart unnoticed, so Task 8 drives one prompt through both and compares prompts, files and commits. A cut round could be repeated or closed on part of its reviewers, which Task 9 covers at every step and in both directions between a session and a headless run.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_planning_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Let a terminal drive record reports, remember used answers and drop a step _(layer: devscene-flow-host)_ _(points: 10)_
2. [x] **Task 2** — Run the task engine's setup row in a terminal _(layer: devscene-flow-host)_ _(points: 10)_
3. [x] **Task 3** — Tell the user's edits of the plan files from the run's _(layer: devscene-flow-host)_ _(points: 20)_
4. [ ] **Task 4** — Keep the commits after a stopped walk off the user's edits _(layer: devscene-flow-host)_ _(points: 8)_
5. [ ] **Task 5** — Let the planning row stop for its agents and go on _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Drive the task engine's start and planning from a terminal _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Open `run` and `returned` to the task engine _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Hold a task run typed in a terminal equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Prove interruptions, stops and changes of route _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Prove the user's changes survive, in a run copy and in the main checkout _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Free the flow host from the planning instructions the session loses _(layer: devscene-flow-host)_ _(points: 8)_
12. [ ] **Task 12** — Name the task engine in the shipped walker script and graphs _(layer: cli)_ _(points: 15)_
13. [ ] **Task 13** — Let the plugin corpus checks admit the cut planning instructions _(layer: cli)_ _(points: 15)_
14. [ ] **Task 14** — Bring the other shipped comments and state-directory READMEs in line _(layer: cli)_ _(points: 10)_
15. [ ] **Task 15** — Document the terminal task run in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [ ] **Task 16** — Take the task run's start out of the shared session modules _(layer: plugin)_ _(points: 20)_
17. [ ] **Task 17** — Give the implementation half what it needs after the flow host's planning _(layer: plugin)_ _(points: 15)_
18. [ ] **Task 18** — Cut the task run's command and planning instructions to the session's part _(layer: plugin)_ _(points: 20)_
19. [ ] **Task 19** — Leave the planning core to semi-autonomous planning and the prompts _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Say in the plugin's flow documents how a typed task run runs _(layer: plugin)_ _(points: 15)_
21. [ ] **Task 21** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
22. [ ] **Task 22** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
23. [ ] **Task 23** — Document how a task run typed in a terminal runs _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. What semi-autonomous planning reads still tells it everything it does itself."* and *"The documentation says how a task run typed in a terminal runs, and which part of it still follows the session's instructions."*

**Derivation entry A — files naming the flow's command, its planning instructions or its setup graph (command).** Re-run verbatim:

```
git grep -lE 'task_plan_writing_instructions_autonomous|branch-start-plan-autonomous|task_setup|task_plan_writing_instructions_core' -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md 'harness-runs/*/README.md' README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ':(exclude,glob)docs/*-research/**'
```

**Derivation entry B — files that speak of a flow typed in a terminal (command).** Re-run verbatim:

```
git grep -lE 'terminal_walk\.md|flow (typed|started) (in|from) a terminal|docs catalog run (typed|started) (in|from) a terminal|(typed|started) (in|from) a terminal' -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md 'harness-runs/*/README.md' README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ':(exclude,glob)docs/*-research/**'
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its start or planning.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out of A and B because they record what was true when they were written. Rows 1, 2 and 62 are changed by this story though no entry reaches them.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/terminal_walk.md` | — | the module entry B's pattern names | `change` | Task 16 |
| 2 | `plugin/instructions/prompt_injection_screen.md` | — | its session steps for the task engine | `change` | Task 16 |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md` (§1.4, §1.5, §1.7, §2.2, §2.3, §2.5) | — | A, B | `change` | Task 16 |
| 4 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A | `change` | Task 17 |
| 5 | `plugin/commands/branch-start-plan-autonomous.md` | — | A | `change` | Task 18 |
| 6 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 18 |
| 7 | `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md` | — | A | `change` | Task 19, with the core it forks |
| 8 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A, B | `change` | Task 20 |
| 9 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | B | `change` | Task 20 |
| 10 | `plugin/commands/branch-start-plan-semi-autonomous.md` | — | A | `no-change` | starts the semi-autonomous flow, which stays |
| 11 | `plugin/commands/branch-answer.md` | — | A | `no-change` | cites the clarification channel, whose heading and format stay |
| 12 | `plugin/instructions/clarification_digest_instructions.md` | — | A | `no-change` | as row 11 |
| 13 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A | `no-change` | cites the two contracts that stay; its flow is not this branch's |
| 14 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A | `no-change` | cites the ask-vs-assume policy, which stays |
| 15 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 16 | `plugin/agents/layer-implementer.md` | — | A | `no-change` | cites the ask-vs-assume policy, which stays |
| 17 | `plugin/agents/task-plan-writer.md` | — | A | `no-change` | names the core's dispatch block, which stays |
| 18 | `plugin/agents/task-plan-reviewer.md` | — | A | `no-change` | as row 17 |
| 19 | `plugin/agents/architecture-reviewer.md` | — | A | `no-change` | as row 17 |
| 20 | `plugin/agents/business-parity-reviewer.md` | — | A | `no-change` | as row 17 |
| 21 | `plugin/agents/ui-tests-plan-writer.md` | — | A | `no-change` | as row 17 |
| 22 | `plugin/agents/ui-tests-plan-reviewer.md` | — | A | `no-change` | as row 17 |
| 23 | `cli/templates/scripts/README.md` | — | A, B | `change` | Task 12 |
| 24 | `cli/templates/scripts/flows/task_setup.graph.json` (`description`) | template | A | `change` | Task 12 |
| 25 | `cli/templates/scripts/flows/task_plan_writing.graph.json` (`description`) | template | A | `change` | Task 12 |
| 26 | `cli/templates/scripts/lib/harness-run-lib.sh` (`THE PLANNING PATHS ARE A MIRROR`) | template | A | `change` | Task 14 |
| 27 | `cli/templates/scripts/prompt-injection-screen.sh` (header) | template | A | `change` | Task 14 |
| 28 | `cli/templates/state-dir/flow_progress/README.md` | template | B | `change` | Task 14 |
| 29 | `cli/templates/state-dir/clarification_digests/README.md` | template | B | `change` | Task 14 |
| 30 | `cli/templates/state-dir/ui_test_plans/README.md` | template | B | `change` | Task 14 |
| 31 | `cli/templates/scripts/autonomous-watcher.sh` | template | A, B | `no-change` | names the core as a file the driver needs, and says a terminal flow never reaches the watcher; both stay true |
| 32 | `cli/templates/scripts/run-summary.sh` | template | B | `no-change` | the session still records the reviewers' reports through it |
| 33 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json` | template | B | `no-change` | the docs catalog flow |
| 34 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json` | template | B | `no-change` | the docs catalog flow |
| 35 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the four scripts it names are still run by the sessions of typed flows |
| 36 | `cli/templates/state-dir/docs_catalog/README.md` | — | B | `no-change` | about the docs phases |
| 37 | `cli/templates/state-dir/improvement_observations/README.md` | template | B | `no-change` | the session of a typed task run still writes that file |
| 38 | `cli/templates/state-dir/run_summaries/README.md` | template | B | `no-change` | the session of a typed task run still writes its section |
| 39 | `cli/templates/state-dir/test_fix_plans/README.md` | template | B | `no-change` | about a user-review round |
| 40 | `cli/README.md` | — | A | `no-change` | names the graphs as shipped files only |
| 41 | `scripts/flows/task_setup.graph.json` | self-adopted | A | `change` | Task 21 |
| 42 | `scripts/flows/task_plan_writing.graph.json` | self-adopted | A | `change` | Task 21 |
| 43 | `scripts/lib/harness-run-lib.sh` | self-adopted | A | `change` | Task 21 |
| 44 | `scripts/prompt-injection-screen.sh` | self-adopted | A | `change` | Task 21 |
| 45 | `harness-runs/flow_progress/README.md` | self-adopted | B | `change` | Task 21 |
| 46 | `harness-runs/clarification_digests/README.md` | self-adopted | B | `change` | Task 21 |
| 47 | `scripts/autonomous-watcher.sh` | self-adopted | A, B | `no-change` | as row 31 |
| 48 | `scripts/run-summary.sh` | self-adopted | B | `no-change` | as row 32 |
| 49 | `scripts/flows/docs_catalog_setup.graph.json` | self-adopted | B | `no-change` | as row 33 |
| 50 | `scripts/flows/docs_catalog_documents.graph.json` | self-adopted | B | `no-change` | as row 34 |
| 51 | `harness-runs/improvement_observations/README.md` | self-adopted | B | `no-change` | as row 37 |
| 52 | `harness-runs/run_summaries/README.md` | self-adopted | B | `no-change` | as row 38 |
| 53 | `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 39 |
| 54 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for a dated record |
| 55 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 15 |
| 56 | `docs/instruction-files.md` | — | A, B | `change` | Task 22 |
| 57 | `docs/cli.md` | — | B | `change` | Task 23 |
| 58 | `docs/watcher.md` | — | A, B | `change` | Task 23 |
| 59 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 23 |
| 60 | `docs/converging-plan-reviews.md` (the citation of `## Override 6`) | — | A, B | `change` | Task 23 |
| 61 | `docs/config.md` | — | B | `no-change` | already says a typed task run gets no end-of-run checks and runs the interactive tests |
| 62 | `plugin/instructions/run_reports.md`, `plugin/instructions/task_plan_writing_instructions_core.md` | — | the steps the flow host takes over, and the core semi-autonomous planning reads | `change` | Task 17 and Task 19 |
| 63 | `docs/development.md` | — | A, B | `no-change` | names the core in a check that still runs, and describes headless runs |
| 64 | `docs/github-run-control.md` | — | A | `no-change` | cites the clarification channel, whose heading stays |
| 65 | `docs/outer-loop-verification.md` | — | A | `no-change` | a dated record |
| 66 | `docs/sandbox-verification.md` | — | A, B | `no-change` | dated measurements |
| 67 | `docs/second-runtime-port-decision.md` | — | A | `no-change` | a decision record of what was true when it was made |
| 68 | `docs/remote-execution.md` | — | B | `no-change` | speaks of jobs, and of the interactive tests a terminal runs |
| 69 | `schemas/README.md` | — | A | `no-change` | names the graphs as validated files only |
| 70 | `schemas/devscene.config.schema.json` | — | B | `no-change` | `phases.qa` still runs in a terminal session only |
| 71 | `ARCHITECTURE.md` | — | B | `no-change` | speaks of what a person types, not of who takes the steps |
| 72 | `.claude/context/plugin.md` | — | A, B | `no-change` | a conventions document; the falsified sentences go to `corpus_staleness` |
| 73 | `.claude/context/devscene-flow-host.md` | — | B | `no-change` | a conventions document; the falsified sentences go to `corpus_staleness` |
| 74 | `cli/templates/scripts/flow-walker.sh` and its copy `scripts/flow-walker.sh` (header) | both | the script the two verbs hand off through | `change` | Task 12 and Task 21 |
