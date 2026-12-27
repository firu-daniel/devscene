# Story: A user-review round typed in a terminal makes its fixes over the headless round's graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round's start and fix planning to the flow host today. From the committed fix plan on, its session follows long instructions: it picks each finding, builds the prompts of its implementer and its reviewer, reads their returns, commits and ticks. A headless round does the same from the `user_review_fixes` graph and the flow host's code. This story moves the typed round's fixes onto that graph, up to the ledger entry that says all fixes are implemented. The session then goes on with the UI-test plan update and everything after it from its instructions, as today.

**How it works.** The mechanism is the one that already drives a typed task run's implementation and a typed round's planning. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, or until its part is done, prints one action and exits.

**What is new.**

- A fix has a reviewer, and its failed reviews count towards a limit across calls and routes. An interrupted fix is put back, but its review files stay.
- A round has a number. An older round's leftovers and answers must not reach a newer one, and a newer review file must not cut the fixes of the round at work.
- Once all fixes are committed, a typed round no longer asks about uncommitted files, because the steps after that are the session's.

**What binds every task.**

- A headless run, a docs catalog run, a typed task run, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.

**Ship order.** The flow host ships before `cli`, although `cli` is the first configured layer, because the shipped texts describe a command that must exist. The flow host's README follows `cli`, whose header it cites. The plugin follows, and the catch-all layer is last.

**Top risks:** A file of the user's could go into a fix's commit or be lost when an interrupted fix is undone, which Tasks 1 and 3 prevent and Task 12 proves in both kinds of checkout. An interrupted fix could be lost, repeated or committed as another's, or its failed reviews forgotten, which Tasks 3 to 5 prevent and Task 11 proves on both routes. The two routes could come apart unnoticed, so Task 10 drives the same plans through both and compares them.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_fixes_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Tell the user's files from those of a round's fix _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Keep an answer to its own fix and a check to its own round _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Let one call of a typed run hold a round's fix _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Run a round's fixes in a typed round _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Drive a round's fixes from a terminal _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Show in the command what a typed round does up to its fixes _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Let the shared planted round implement its fixes _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Prove that a round starts its fixes, and a fixed one goes straight on _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Carry the other planning suites on to the implemented fixes _(layer: devscene-flow-host)_ _(points: 10)_
10. [x] **Task 10** — Hold typed fixes equal to headless ones _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove interruptions, stops and changes of route in the fixes _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove the user's changes survive the fixes _(layer: devscene-flow-host)_ _(points: 20)_
13. [x] **Task 13** — Prove the fixes' observations reach the round once _(layer: devscene-flow-host)_ _(points: 15)_
14. [x] **Task 14** — Bring the shipped texts in line _(layer: cli)_ _(points: 10)_
15. [x] **Task 15** — Document the typed fixes in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [x] **Task 16** — Take a round's fixes out of the shared autonomous modules _(layer: plugin)_ _(points: 15)_
17. [ ] **Task 17** — Start the round's instructions after the fixes _(layer: plugin)_ _(points: 20)_
18. [ ] **Task 18** — Send the round's command on after the fixes _(layer: plugin)_ _(points: 10)_
19. [ ] **Task 19** — Say in the plugin's flow documents who makes a round's fixes _(layer: plugin)_ _(points: 10)_
20. [ ] **Task 20** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
21. [ ] **Task 21** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
22. [ ] **Task 22** — Document how a typed round makes its fixes _(layer: general)_ _(points: 20)_
23. [ ] **Task 23** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. Everything after the fixes still finds what it does itself, and so do the supervised and semi-autonomous user-review flows."* and *"The documentation says how the fixes of a user-review round typed in a terminal run, and which part of the round still follows the session's instructions."*

**Derivation entry A — files naming the round's command, its instruction files or the fixes graph (command).** Re-run verbatim:

```
git grep -lE "user_review_fixes|branch-start-user-review-fix-autonomous|user_review_fix_plan_writing_instructions" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of the hand-over point or of a flow typed in a terminal (command).** Re-run verbatim:

```
git grep -lE "committed fix plan|fix planning|start and planning|terminal_walk\.md|(typed|started) (in|from) a terminal|session_observations" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round a step of its fixes.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written. Rows 4 and 9 also name files no entry reaches: the observations module, and the fixes core, whose text neither pattern matches.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 18 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A, B | `change` | Task 17 |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 16 |
| 4 | `plugin/instructions/improvement_observations_instructions.md` | — | speaks of a round whose planning the flow host drove | `change` | Task 17 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 19 |
| 6 | `plugin/instructions/unit_loop_core.md`, `plugin/instructions/mode_contract.md` | — | A | `no-change` | row `UR-A` and the contract serve the semi-autonomous flow, and the flow host's row is built from `UR-A` |
| 7 | `plugin/instructions/user_review_fixes_instructions_semi_autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions.md`, `plugin/commands/branch-implement-user-review-semi-autonomous.md`, `plugin/commands/branch-implement-user-review.md`, `plugin/commands/branch-start-user-review-fix-plan.md` | — | A | `no-change` | the semi-autonomous and supervised flows |
| 8 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 9 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | the core of rows 2 and 7 | `no-change` | the semi-autonomous flow runs its Phase A, and both flows its later phases |
| 10 | `plugin/agents/architecture-reviewer.md`, `plugin/agents/business-parity-reviewer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/agents/user-review-fix-plan-writer.md` | — | A | `no-change` | name the cores' steps and dispatch blocks, which stay |
| 11 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 14 |
| 12 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md` | template | B | `change` | Task 14 |
| 13 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `plan_revisions/README.md`, `run_summaries/README.md`, `scratch/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | the planning, or parts of a round its session still does |
| 14 | `cli/templates/scripts/flows/user_review_fixes.graph.json`, `user_review_fix_planning.graph.json`, `user_review_ui_test_plan.graph.json`, `user_review_branch_statistics.graph.json` in the same folder | template | A, B | `no-change` | any change would change the digest of every running round; Task 23 records what the descriptions still say |
| 15 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 16 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh` | template | A, B | `no-change` | headless runs; the screen the flow host already runs; the summary the round's session still writes |
| 17 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 18 | `cli/README.md` | — | A | `no-change` | names the graphs as shipped files only |
| 19 | `scripts/flow-walker.sh`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md` | self-adopted | B | `change` | Task 20 |
| 20 | `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, and the eight graphs of rows 14 and 15 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 14 to 16 |
| 21 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 13 |
| 22 | `scripts/check-command-spelling.sh` | — | A | `no-change` | an exemption for a dated record |
| 23 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 15 |
| 24 | `docs/instruction-files.md` | — | A, B | `change` | Task 21 |
| 25 | `docs/cli.md` | — | A, B | `change` | Task 22 |
| 26 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 23 |
| 27 | `docs/config.md` | — | B | `no-change` | already says that a round typed in a terminal gets no end-of-run checks |
| 28 | `docs/converging-plan-reviews.md` | — | A, B | `no-change` | speaks of a typed round's planning, which stays as it is |
| 29 | `docs/development.md`, `docs/remote-execution.md` | — | A, B | `no-change` | speak of gates, or of jobs |
| 30 | `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records |
| 31 | `schemas/README.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | name the graphs as validated files, or what a key means |
| 32 | `ARCHITECTURE.md` | — | B | `no-change` | speaks of what a person types |
| 33 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
