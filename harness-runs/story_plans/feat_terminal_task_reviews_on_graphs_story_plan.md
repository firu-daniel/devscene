# Story: A task run typed in a terminal reviews its branch over the headless run's graphs

## Context

`/devscene:branch-start-plan-autonomous` hands its planning and implementation to the flow host today. From the last task on, its session follows long instructions through the parity, architecture, code and skeptic reviews: it builds each reviewer's prompt, reads the return, has a review checked, asks the reviewer's questions, runs the fixes, commits and ticks. A headless run does the same from four graphs and the flow host's code. This story moves the typed run's reviews onto those graphs, up to the ledger entry that says the skeptic review's findings are fixed. The session then goes on with the interactive tests, the gates and the closing steps from its instructions, as today.

**How it works.** The mechanism is the one that already drives a typed run's implementation. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, or until its part is done, prints one action and exits. The next call goes on with what the agent returned.

**What is new.** A headless run clears whatever an interrupted review left in the review's files, and its fixes commit every changed file. The user works in the same checkout as a typed run, so neither may happen there. The flow host therefore records whose a file is during a review too, asks before a reviewer could overwrite a change of the user's, and leaves the user's files out of a review's commits.

**One change to headless runs.** Killed between a tick and the commit that should hold it, a headless run continued headless takes the tick for done. Both routes now take such a tick back.

**What binds every task.**

- Apart from that gap, a headless run, a docs catalog run, and a task run's start, planning and implementation behave as before.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed run.
- The supervised and semi-autonomous flows, the user-review fix flow, and the fixes of the interactive tests and gates keep every instruction they read.
- There is no fallback to the old way and no setting for it.

**Ship order.** The commit script's wider flag ships first, because the flow host passes it. The shipped texts that describe the finished command come after the flow host, although `cli` is the first configured layer. The plugin follows, and the catch-all layer is last.

**Top risks:** A change of the user's could be overwritten by a reviewer or swept into a review's commit, which Tasks 3 and 5 prevent and Task 12 proves in both kinds of checkout. A reviewer's answered question could be lost, or reach another review, because delivery and commit fall into different calls; Task 4 carries it over and Task 10 compares it with a headless run. The two routes could come apart in what they do after a kill, which Task 11 covers in all four orders.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_reviews_on_graphs/task_<K>_plan.md`.

1. [ ] **Task 1** — Let a review's commits leave named files out _(layer: cli)_ _(points: 20)_
2. [ ] **Task 2** — Pass the leave-out list with a review's commits _(layer: devscene-flow-host)_ _(points: 10)_
3. [ ] **Task 3** — Tell the user's files from a review's _(layer: devscene-flow-host)_ _(points: 20)_
4. [ ] **Task 4** — Let a review's memory pass between two calls _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Keep the user's files safe around a review _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Let a review row stop for its agents and go on _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Take back a tick that no commit holds, on both routes _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Drive the four review rows from a terminal _(layer: devscene-flow-host)_ _(points: 15)_
9. [ ] **Task 9** — Carry the planted task run on to the reviews _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Hold typed reviews equal to headless ones _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Prove interruptions, stops and changes of route in the reviews _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Prove the user's changes survive the reviews _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Document the typed reviews in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
14. [ ] **Task 14** — Bring the shipped script texts and one check in line _(layer: cli)_ _(points: 10)_
15. [ ] **Task 15** — Cut the command and the session's part to what the session does _(layer: plugin)_ _(points: 10)_
16. [ ] **Task 16** — Start the orchestration instructions after the reviews _(layer: plugin)_ _(points: 20)_
17. [ ] **Task 17** — Say in the plugin's flow documents who reviews a typed run _(layer: plugin)_ _(points: 10)_
18. [ ] **Task 18** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
19. [ ] **Task 19** — Remove the unused report instructions and update the maintainer notes _(layer: general)_ _(points: 10)_
20. [ ] **Task 20** — Document how a typed run reviews its branch _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests' and the gates' fixes, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves."* and *"The documentation says how the reviews of a task run typed in a terminal run, and which part of the run still follows the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or a review graph (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|branch-start-plan-autonomous|task_(parity|architecture|branch|skeptic)_review" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the hand-over point, the leave-out flag, the report instructions or the two instruction files (command).** Re-run verbatim:

```
git grep -lE "implemented plan|every task (is )?committed|leave-out|plan_orchestration_instructions_autonomous|task_plan_writing_instructions_autonomous|instructions/run_reports\.md" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its reviews.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out of A and B because they record what was true when they were written. The rows marked *no entry* are listed though none reaches them.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-plan-autonomous.md` | — | B | `change` | Task 15 |
| 2 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 15 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 16 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A | `change` | Task 16 |
| 5 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | no entry; holds the review phases | `change` | Task 16, two sentences on recording reports; every phase stays for the semi-autonomous flow and as the prompts' source |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A, B | `change` | Task 17 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A | `change` | Task 17 |
| 8 | `plugin/instructions/run_reports.md` | — | no entry; the file B's pattern names | `change` | Task 19, deleted: its only reader was the session that ran the reviews |
| 9 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A | `no-change` | the docs catalog flow |
| 10 | `plugin/instructions/clarification_digest_instructions.md` | — | B | `no-change` | cites the clarification channel, whose heading and format stay |
| 11 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | B | `no-change` | the user-review flow |
| 12 | `plugin/commands/branch-answer.md`, `plugin/agents/layer-implementer.md` | — | B | `no-change` | cite the clarification channel and the ask-vs-assume policy, which stay |
| 13 | `plugin/instructions/unit_loop_core.md`, `plugin/instructions/terminal_walk.md` | — | no entry; the loop's rows and the typed walk's module | `no-change` | the semi-autonomous flow runs the review rows; the call and the actions stay as they are |
| 14 | `cli/templates/scripts/commit-on-branch.sh`, `cli/templates/scripts/lib/unit-commit-lib.sh` | template | B | `change` | Task 1 |
| 15 | `cli/templates/scripts/flow-walker.sh` (header) | template | A, B | `change` | Task 14 |
| 16 | `cli/templates/scripts/run-summary.sh` (header) | template | A | `change` | Task 14 |
| 17 | `cli/templates/scripts/README.md` | — | A, B | `change` | Task 14 |
| 18 | `cli/templates/state-dir/flow_progress/README.md` | template | A | `change` | Task 14 |
| 19 | the four review graphs, `task_setup.graph.json` and `task_plan_writing.graph.json` under `cli/templates/scripts/flows/` | template | A | `no-change` | they name no caller that changes, and any change would change every run's graph digest |
| 20 | `docs_catalog_setup.graph.json`, `docs_catalog_documents.graph.json` under `cli/templates/scripts/flows/` | template | A | `no-change` | the docs catalog flow |
| 21 | `cli/templates/scripts/autonomous-watcher.sh` | template | A | `no-change` | headless runs only |
| 22 | `cli/templates/scripts/prompt-injection-screen.sh` | template | A, B | `no-change` | who runs it does not change |
| 23 | `cli/templates/claude/settings.autonomous.json` | — | A | `no-change` | the scripts it names are still run by the sessions of typed flows |
| 24 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` | template | A | `no-change` | they describe the closing phase, the docs flow, the gates, the planning or a user-review round |
| 25 | `scripts/commit-on-branch.sh`, `scripts/lib/unit-commit-lib.sh` | self-adopted | B | `change` | Task 18 |
| 26 | `scripts/flow-walker.sh` | self-adopted | A, B | `change` | Task 18 |
| 27 | `scripts/run-summary.sh` | self-adopted | A | `change` | Task 18 |
| 28 | `harness-runs/flow_progress/README.md` | self-adopted | A | `change` | Task 18 |
| 29 | `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh` and the eight graphs under `scripts/flows/` that A reaches | self-adopted | A, B | `no-change` | as rows 19 to 22 |
| 30 | `harness-runs/clarification_digests/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 24 |
| 31 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for a dated record |
| 32 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 13 |
| 33 | `docs/instruction-files.md` | — | A, B | `change` | Task 19 |
| 34 | `docs/cli.md` | — | A, B | `change` | Task 20 |
| 35 | `docs/watcher.md` | — | A, B | `change` | Task 20 |
| 36 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 20 |
| 37 | `docs/structured-agent-returns.md` | — | B | `change` | Task 20, a dated sentence: it cites the removed file |
| 38 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | A | `no-change` | still true: a typed task run gets no end-of-run checks and runs the interactive tests |
| 39 | `docs/converging-plan-reviews.md`, `docs/development.md`, `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/second-runtime-port-decision.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records, or text on another subject |
| 40 | `docs/remote-execution.md`, `docs/github-run-control.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of jobs, or of what a person types, not of who takes the steps |
| 41 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
