# Story: A user-review round typed in a terminal updates its UI-test plan over the headless round's graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round's start, fix planning and fixes to the flow host today. After the last fix its session follows instructions: it starts the agent that updates the branch's UI-test plan, reads its return, commits the plan and ticks the ledger. A headless round does the same from the `user_review_ui_test_plan` graph and the flow host's code. This story moves the typed round's update onto that graph, up to the ledger entry that says it is done, `RU`. The session then goes on with the interactive tests and everything after them from its instructions, as today.

**How it works.** The mechanism is the one that already drives a typed round's planning and fixes. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, or until its part is done, prints one action and exits.

**What is new.**

- The update's writer always starts from the committed plan, and a headless run throws away whatever else is in the plan's files. A typed run may not do that to a change of the user's. The record of the started update, which exists already, says which changes are the run's.
- The update belongs to the round in the ledger, so a newer review file does not take it over.

**What binds every task.**

- A headless run, a docs catalog run, a typed task run, a typed round's start, planning and fixes, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.

**Ship order.** The flow host ships before `cli`, although `cli` is the first configured layer, because the shipped texts describe a command that must exist. The flow host's README follows `cli`, whose header it cites. The plugin follows, and the catch-all layer is last.

**Top risks:** A plan edit of the user's could be thrown away or committed, or an interrupted agent's half-made plan committed, which Tasks 1 and 2 prevent and Tasks 8 and 9 prove. A newer review file or an edited input could mix two rounds or repeat a committed update, which Task 3 prevents. The two routes could come apart unnoticed, so Task 7 drives the same update through both and compares them.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_ui_test_plan_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Keep the user's UI-test plan edits out of an update _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Run the UI-test plan update in a typed round _(layer: devscene-flow-host)_ _(points: 20)_
3. [ ] **Task 3** — Drive a round's update from a terminal _(layer: devscene-flow-host)_ _(points: 20)_
4. [ ] **Task 4** — Show in the command what a typed round does up to its update _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Let the shared planted round update its UI-test plan _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Prove that an updated round goes straight on _(layer: devscene-flow-host)_ _(points: 15)_
7. [ ] **Task 7** — Hold a typed update equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Prove interruptions, stops and changes of route in the update _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Prove the user's changes survive the update _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Prove the update's observations reach the round once _(layer: devscene-flow-host)_ _(points: 10)_
11. [ ] **Task 11** — Bring the shipped texts in line _(layer: cli)_ _(points: 10)_
12. [ ] **Task 12** — Document the typed update in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Take the update out of the shared autonomous modules _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Start the round's instructions after the update _(layer: plugin)_ _(points: 15)_
15. [ ] **Task 15** — Send the round's command on after the update _(layer: plugin)_ _(points: 10)_
16. [ ] **Task 16** — Say in the plugin's flow documents who updates the UI-test plan _(layer: plugin)_ _(points: 10)_
17. [ ] **Task 17** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
18. [ ] **Task 18** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
19. [ ] **Task 19** — Document how a typed round updates its UI-test plan _(layer: general)_ _(points: 15)_
20. [ ] **Task 20** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. Everything after the update still finds what it does itself, the round's closing summary included, and so do the supervised and semi-autonomous user-review flows."* and *"The documentation says how the UI-test plan update of a user-review round typed in a terminal runs, and which part of the round still follows the session's instructions."*

**Derivation entry A — files naming the update's step or its graph (command).** Re-run verbatim:

```
git grep -lE "user_review_ui_test_plan|QA\.0|ui-test-augment|UI-test plan update" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of the hand-over point or of a flow typed in a terminal (command).** Re-run verbatim:

```
git grep -lE "implemented fixes|after .?R3|planning and (its|the) fixes|until its fixes are made|(typed|started) (in|from) a terminal|terminal_walk\.md" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round a step of its UI-test plan update.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written. Row 4 also names a file no entry reaches: the observations module, whose text neither pattern matches.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 15 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A, B | `change` | Task 14 |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 13 |
| 4 | `plugin/instructions/improvement_observations_instructions.md` | — | speaks of a round whose planning and fixes the flow host drove | `change` | Task 13 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 16 |
| 6 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | A | `no-change` | the writer's prompt is cut from its `### QA.0`, and the semi-autonomous flow runs that step |
| 7 | `plugin/agents/ui-tests-plan-writer.md` | — | A | `no-change` | names the prompt block, which stays |
| 8 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 9 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 11 |
| 10 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/ui_test_plans/README.md` | template | A, B | `change` | Task 11 |
| 11 | `cli/templates/state-dir/clarification_digests/README.md`, and `docs_catalog/README.md`, `plan_revisions/README.md`, `run_summaries/README.md`, `scratch/README.md`, `test_fix_plans/README.md` in the same folder | template | B | `no-change` | the planning, other flows, or parts of a round its session still does |
| 12 | `cli/templates/scripts/flows/user_review_ui_test_plan.graph.json` | template | A | `no-change` | any change would change the digest of every running round; Task 20 records what its description still says |
| 13 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 14 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh` | template | A, B | `no-change` | headless runs; the screen the flow host already runs; the summary the round's session still writes |
| 15 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 16 | `cli/README.md` | — | A | `no-change` | names the graph as a shipped file only |
| 17 | `scripts/flow-walker.sh`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md` | self-adopted | A, B | `change` | Task 17 |
| 18 | `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, and the five graphs of rows 12 and 13 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 12 to 14 |
| 19 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 11 |
| 20 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 12 |
| 21 | `docs/instruction-files.md` | — | A, B | `change` | Task 18 |
| 22 | `docs/cli.md` | — | A, B | `change` | Task 19 |
| 23 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 20 |
| 24 | `docs/config.md` | — | B | `no-change` | already says that a round typed in a terminal gets no end-of-run checks |
| 25 | `docs/converging-plan-reviews.md` | — | B | `no-change` | speaks of a typed round's planning, which stays as it is |
| 26 | `docs/development.md`, `docs/remote-execution.md`, `docs/github-run-control.md` | — | A, B | `no-change` | speak of gates, of jobs, or of a round's progress comment |
| 27 | `docs/sandbox-verification.md` | — | B | `no-change` | a dated record |
| 28 | `schemas/README.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | name the graph as a validated file, or what a key means |
| 29 | `ARCHITECTURE.md` | — | B | `no-change` | speaks of what a person types |
| 30 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
