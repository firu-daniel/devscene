# Story: A task run typed in a terminal implements its plan over the headless run's graph

## Context

`/devscene:branch-start-plan-autonomous` hands its planning to the flow host today. From the committed plan on, its session follows long instructions: it picks each task, builds the implementer's prompt, reads its return, commits and ticks. A headless run does the same from the `task_implementation` graph and the flow host's code. This story moves the typed run's implementation onto that graph, up to the ledger entry that says all tasks are implemented. The session then goes on with the reviews from its instructions, as today.

**How it works.** The mechanism is the one that already drives a typed run's planning. The session calls the main checkout's `flow-walker.sh`. Each call runs the flow host until it needs an agent or an answer, or until its part is done, prints one action and exits. The next call goes on with what the agent returned.

**What is new.** A planning commit takes a fixed list of paths. A task's commit takes everything that changed, and a headless run first wipes whatever an interrupted task left. The user works in the same checkout as a typed run, so neither may happen there. The flow host therefore records what was uncommitted when an implementer went out, leaves the user's files out of the commit, and puts back only what the interrupted implementer changed, keeping a copy.

**What binds every task.**

- A headless run, a docs catalog run, and a task run's start and planning behave as before. Whatever is new sits behind a value only a typed task run passes.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- No agent session is started by the flow host in a typed run.
- The supervised and semi-autonomous flows, the user-review fix flow and the reviews' fixes keep every instruction they read.
- There is no fallback to the old way and no setting for it.

**Ship order.** The commit script's new flag ships first, because the flow host passes it. The flow host follows. The shipped texts that describe the finished command come after it, although `cli` is the first configured layer. The plugin follows, and the catch-all layer is last.

**Top risks:** A file of the user's could be swept into a task's commit or lost when an interrupted task is undone, which Tasks 2 and 3 prevent and Task 11 proves in both kinds of checkout. The two routes could come apart unnoticed, so Task 9 drives one plan through both and compares prompts, files and commits. A return could be taken for the wrong task after another run went on, which Task 5 refuses and Task 10 covers in both directions.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_implementation_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Let a task's commit leave named files out _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Tell the user's files from a task's _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Undo an interrupted task and keep a copy _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Let the unit loop's memory pass between two calls _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Prepare the terminal drive for a loop of tasks _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Let the implementation row stop for its agent and go on _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Drive the implementation row from a terminal _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Carry the planning suites on to the implemented plan _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Hold a typed implementation equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Prove interruptions, stops and changes of route _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove the user's changes survive the implementation _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Document the typed implementation in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
13. [x] **Task 13** — Bring the shipped script texts in line _(layer: cli)_ _(points: 8)_
14. [x] **Task 14** — Cut the command and the session's part to what the session does _(layer: plugin)_ _(points: 15)_
15. [ ] **Task 15** — Start the orchestration instructions at the reviews _(layer: plugin)_ _(points: 15)_
16. [ ] **Task 16** — Say in the plugin's flow documents who implements a typed run _(layer: plugin)_ _(points: 10)_
17. [ ] **Task 17** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
18. [ ] **Task 18** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 8)_
19. [ ] **Task 19** — Document how a typed run implements its plan _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The reviews' fixes, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves."* and *"The documentation says how the implementation of a task run typed in a terminal runs, and which part of the run still follows the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or the implementation graph (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|branch-start-plan-autonomous|task_implementation" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the hand-over point, the commit script's unit flags or the two instruction files (command).** Re-run verbatim:

```
git grep -lE "committed plan|start and planning|require-work|plan_orchestration_instructions_autonomous|task_plan_writing_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its implementation.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out of A and B because they record what was true when they were written. Rows 39 to 42 are listed though no entry reaches them.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-plan-autonomous.md` | — | A, B | `change` | Task 14 |
| 2 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A | `change` | Task 14 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 15 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A, B | `change` | Task 15 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A, B | `change` | Task 16 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 16 |
| 7 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A | `no-change` | the docs catalog flow |
| 8 | `plugin/instructions/clarification_digest_instructions.md` | — | B | `no-change` | cites the clarification channel, whose heading and format stay |
| 9 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | B | `no-change` | the user-review flow |
| 10 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | B | `no-change` | the user-review flow |
| 11 | `plugin/commands/branch-answer.md` | — | B | `no-change` | cites the clarification channel, which stays |
| 12 | `plugin/agents/layer-implementer.md` | — | B | `no-change` | cites the ask-vs-assume policy, which stays; the agent works the same way on both routes |
| 13 | `cli/templates/scripts/commit-on-branch.sh` | template | B | `change` | Task 1 |
| 14 | `cli/templates/scripts/flow-walker.sh` (header) | template | A, B | `change` | Task 13 |
| 15 | `cli/templates/scripts/README.md` | — | A, B | `change` | Task 13 |
| 16 | `cli/templates/state-dir/flow_progress/README.md` | template | A | `change` | Task 13 |
| 17 | `cli/templates/scripts/flows/task_implementation.graph.json` | template | A | `no-change` | its description names no caller, and any change to it would change every run's graph digest |
| 18 | `cli/templates/scripts/flows/task_setup.graph.json`, `cli/templates/scripts/flows/task_plan_writing.graph.json` | template | A | `no-change` | what they say of a typed task run stays true |
| 19 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json`, `cli/templates/scripts/flows/docs_catalog_documents.graph.json` | template | A | `no-change` | the docs catalog flow |
| 20 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/remote-run.sh`, `cli/templates/github/workflows/devscene-run.yml` | template | A, B | `no-change` | headless runs only |
| 21 | `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh` | template | A, B | `no-change` | who runs them does not change |
| 22 | `cli/templates/claude/settings.autonomous.json` | — | A | `no-change` | the four scripts it names are still run by the sessions of typed flows |
| 23 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` | template | A, B | `no-change` | they describe the closing phase, the docs flow, the planning or a user-review round |
| 24 | `scripts/commit-on-branch.sh`, `scripts/lib/unit-commit-lib.sh` | self-adopted | B | `change` | Task 17 |
| 25 | `scripts/flow-walker.sh` | self-adopted | A, B | `change` | Task 17 |
| 26 | `harness-runs/flow_progress/README.md` | self-adopted | A | `change` | Task 17 |
| 27 | `scripts/autonomous-watcher.sh`, `scripts/remote-run.sh`, `scripts/run-summary.sh`, `scripts/prompt-injection-screen.sh` and the five graphs under `scripts/flows/` that A reaches | self-adopted | A, B | `no-change` | as rows 17 to 21 |
| 28 | `harness-runs/clarification_digests/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 23 |
| 29 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for a dated record |
| 30 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 12 |
| 31 | `docs/instruction-files.md` | — | A, B | `change` | Task 18 |
| 32 | `docs/cli.md` | — | A, B | `change` | Task 19 |
| 33 | `docs/watcher.md` | — | A, B | `change` | Task 19 |
| 34 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 19 |
| 35 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | A | `no-change` | still true: a typed task run gets no end-of-run checks and runs the interactive tests |
| 36 | `docs/converging-plan-reviews.md`, `docs/development.md`, `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/second-runtime-port-decision.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records, or text on another subject |
| 37 | `docs/remote-execution.md`, `docs/github-run-control.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of jobs, or of what a person types, not of who takes the steps |
| 38 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
| 39 | `cli/templates/scripts/lib/unit-commit-lib.sh` | template | the library Task 1 changes | `change` | Task 1 |
| 40 | `plugin/instructions/unit_loop_core.md`, `plugin/instructions/plan_orchestration_instructions_core.md` | — | hold row `A` and Phase A | `no-change` | the semi-autonomous flow runs both, and the reviews' fixes run the same loop |
| 41 | `plugin/instructions/terminal_walk.md` | — | the module A's pattern names | `no-change` | it states the call and the actions for every typed walk, and both stay |
| 42 | `plugin/instructions/improvement_observations_instructions.md` | — | finds a run's dispositioned units | `no-change` | it finds them in committed files, which both routes leave alike |
