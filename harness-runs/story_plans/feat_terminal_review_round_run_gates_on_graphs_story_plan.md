# Story: A user-review round typed in a terminal takes its gates from the headless round's graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round to the flow host until its UI-test plan is updated. After the interactive tests its session still follows instructions for the gates: it starts each gate round and waits, has the test fix plan written and reviewed, runs the test fixes and their reviews, commits and ticks. A headless round does the same from the `user_review_run_gates` graph and the flow host's code. This story moves the typed round's gates onto that graph, up to the ledger entry `RG`.

**How it works.** The mechanism is the one that already drives a typed task run's gates. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, until its time is up while a gate round runs, or until its part is done. It prints one action and exits. The session keeps the interactive tests, the entry `R4`: the flow host hands over there, the session tests, ticks `R4` and issues the first command again. With `R4` skipped, one call goes straight on to the gates. After `RG` the session goes on from its instructions, as today.

**What is new against a task run's gates.**

- A round's test fixes are reviewed layer by layer, and a failed review counts across interruptions.
- Every plan, question and answer belongs to one numbered round, and the ledger's round stays at work until its gates have passed, also beside a newer review file.

**What binds every task.**

- A headless run, a docs catalog run, a typed task run, a typed round's start, planning, fixes and UI-test plan update, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.

**Ship order.** The flow host ships before `cli`, although `cli` is the first configured layer, because the shipped texts describe a command that must exist. The flow host's README follows `cli`, whose header it cites. The plugin follows, and the catch-all layer is last.

**Top risks:** A change of the user's could be swept into a test fix's commit or lost with an interrupted one, which Tasks 1 and 2 prevent and Task 11 proves in both kinds of checkout. A newer review file could make the gates run for the wrong round, or an older round's units be taken for this one's, which Tasks 1 and 5 prevent and Task 8 proves. The two routes could come apart unnoticed, so Task 9 drives the same gates through both and compares them.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_run_gates_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Tell a round's gate files from the user's _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Guard the user's files in a round's gates _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Word a typed round's gate questions _(layer: devscene-flow-host)_ _(points: 10)_
4. [x] **Task 4** — Run the round's Run gates row in a typed round _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Drive a round's gates after the interactive tests _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Show in the command what a typed round does up to its gates _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Carry the shared planted round on to its gates _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Prove which round is at work and where it goes on _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Hold a round's typed gates equal to headless ones _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Prove interruptions, stops and changes of route in a round's gates _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove the user's changes survive a round's gates _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove the gates' observations reach the round once _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Bring the shipped texts and one check in line _(layer: cli)_ _(points: 15)_
14. [ ] **Task 14** — Document a round's typed gates in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
15. [ ] **Task 15** — Take the gates out of the shared autonomous modules _(layer: plugin)_ _(points: 15)_
16. [ ] **Task 16** — Take the gates out of the round's instructions _(layer: plugin)_ _(points: 20)_
17. [ ] **Task 17** — Send the round's command back to the flow host after the tests _(layer: plugin)_ _(points: 10)_
18. [ ] **Task 18** — Say in the plugin's flow documents who runs a typed round's gates _(layer: plugin)_ _(points: 10)_
19. [ ] **Task 19** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
20. [ ] **Task 20** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
21. [ ] **Task 21** — Document how a typed round takes its gates _(layer: general)_ _(points: 20)_
22. [ ] **Task 22** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the documentation phase and the closing steps, the round's closing summary included, still find what they do themselves, and so do the supervised and semi-autonomous flows, their gates included."* and *"The documentation says how the gates of a user-review round typed in a terminal run, and which parts of the round still follow the session's instructions."*

**Derivation entry A — files naming the round's gates, its ledger entries around them or the old hand-over point (command).** Re-run verbatim:

```
git grep -lE "user_review_run_gates|\bRG\b|\bR4\b|after .?RU|updated UI-test plan|UI-test plan update" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal, or name the round's instruction file (command).** Re-run verbatim:

```
git grep -lE "(typed|started) (in|from) a terminal|terminal_walk\.md|user_review_fixes_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round a step of its gates.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written. Rows 11 and 22 also name a file no entry reaches, because its sentence breaks across two lines.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 17 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A | `change` | Task 16 |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md`, `plugin/instructions/improvement_observations_instructions.md` | — | A, B | `change` | Task 15 |
| 4 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 18 |
| 5 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 6 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 13 |
| 7 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/test_fix_plans/README.md` | template | A, B | `change` | Task 13 |
| 8 | `cli/templates/state-dir/clarification_digests/README.md`, and `docs_catalog/README.md`, `plan_revisions/README.md`, `run_summaries/README.md`, `scratch/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | other flows, the planning, the update, or parts of a round its session still does |
| 9 | `cli/templates/scripts/flows/user_review_run_gates.graph.json`, `cli/templates/scripts/flows/user_review_ui_test_plan.graph.json` | template | A | `no-change` | any change would change the digest of every running round; Task 22 records what a description still says |
| 10 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 11 | `cli/templates/scripts/run-test-suite.sh` (header) | template | no entry; says who issues the run form | `change` | Task 13 |
| 12 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh` | template | A, B | `no-change` | headless runs; the screen the flow host already runs; the summary the round's session still writes |
| 13 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 14 | `cli/README.md` | — | A | `no-change` | names the graph as a shipped file only |
| 15 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 14 |
| 16 | `docs/instruction-files.md` | — | A, B | `change` | Task 20 |
| 17 | `docs/cli.md` | — | A, B | `change` | Task 21 |
| 18 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 22 |
| 19 | `docs/config.md` | — | B | `no-change` | already says that a round typed in a terminal gets no end-of-run checks |
| 20 | `docs/converging-plan-reviews.md`, `docs/typecheck-key-decision.md`, `docs/sandbox-verification.md` | — | B | `no-change` | dated records, or a typed round's planning, which stays as it is |
| 21 | `docs/development.md`, `docs/remote-execution.md`, `docs/github-run-control.md` | — | A, B | `no-change` | speak of this repository's checks, of jobs, or of a round's progress comment |
| 22 | `scripts/flow-walker.sh`, `scripts/run-test-suite.sh` | self-adopted | A, B; the second as row 11 | `change` | Task 19 |
| 23 | `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | A, B | `change` | Task 19 |
| 24 | `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, and the six graphs of rows 9 and 10 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 9, 10 and 12 |
| 25 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md` | self-adopted | B | `no-change` | as row 8 |
| 26 | `schemas/README.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | name the graph as a validated file, or what a key means |
| 27 | `ARCHITECTURE.md` | — | B | `no-change` | speaks of what a person types |
| 28 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
