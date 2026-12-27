# Story: A user-review round typed in a terminal takes its documentation phase from the headless round's graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round to the flow host until its gates have passed, apart from the interactive tests. For the documentation phase its session still follows instructions: it works out what to survey, keeps the target list, builds the agents' prompts, commits and ticks. A headless round does the same from the `user_review_docs_survey` graph and the flow host's code. This story moves the typed round's documentation phase onto that graph, up to the ledger entry `R5d`.

**How it works.** The mechanism is the one that already drives a typed task run's documentation phase. The call of `flow-walker.sh` that sees the gates pass goes straight on to the documents. It prints one action whenever it needs an agent or an answer. The session gets the round back at the first open entry after `R5d`.

**What is new against a task run's documentation phase.**

- A headless round ends the phase by returning every modified documentation file to the last commit. In a typed round some of those files are the user's, so only what is shown to be the run's goes back.
- The phase belongs to one numbered round. The ledger's round stays at work until `R5d` is committed, also beside a newer review file, and an older round's answer about a switched-off phase does not count.
- No session runs the documentation phase from instructions any more, so its instruction file keeps only what the prompts are built from.

**What binds every task.**

- Headless runs, docs catalog runs, typed task runs, a typed round up to its gates, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, lists, documents, ticks and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.

**Ship order.** The flow host ships before `cli`, the first configured layer, because the shipped texts describe a command that must exist. Its README follows `cli`, whose header it cites. The plugin comes next, with one `cli` test task inside it, because a registered check has to admit the cut instruction file before the cut. The catch-all layer follows, with one more `cli` test task inside it: that one removes what the checks no longer need, once the maintainer notes are corrected.

**Top risks:** The clean-up at the end of the phase could discard a document the user is editing, which Task 2 prevents and Task 10 proves in both kinds of checkout. A newer review file could leave the older round's documents unwritten, or an older round's answer could switch the phase off, which Tasks 3 and 4 prevent and Task 7 proves. The two routes could come apart unnoticed, so Task 8 drives the same phase through both and compares them.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_docs_phase_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Make the flow host own the docs phase's rules _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Put back only the run's own files at the end of the phase _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Run the round's docs row in a typed round _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Drive a round's docs phase after its gates _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Show in the command what a typed round does up to its documents _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Carry the shared planted round on to its docs phase _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Prove which round is at work and where it goes on _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Hold a round's typed docs phase equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Prove interruptions, stops and changes of route in a round's docs phase _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Prove the user's changes survive a round's docs phase _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove the docs phase's observations reach the round once _(layer: devscene-flow-host)_ _(points: 10)_
12. [ ] **Task 12** — Name the target list's owner in the run report _(layer: devscene-run-report)_ _(points: 5)_
13. [ ] **Task 13** — Bring the shipped texts in line _(layer: cli)_ _(points: 15)_
14. [ ] **Task 14** — Document a round's typed docs phase in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
15. [ ] **Task 15** — Take the docs phase out of the shared autonomous modules _(layer: plugin)_ _(points: 15)_
16. [ ] **Task 16** — Take the docs phase out of the round's instructions _(layer: plugin)_ _(points: 15)_
17. [ ] **Task 17** — Hand the session the round after its docs phase _(layer: plugin)_ _(points: 10)_
18. [ ] **Task 18** — Let the return-contract check admit the cut docs instructions _(layer: cli)_ _(points: 10)_
19. [ ] **Task 19** — Cut the docs phase's instructions to the prompts' text _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Say in the plugin's flow documents who runs a round's docs phase _(layer: plugin)_ _(points: 15)_
21. [ ] **Task 21** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
22. [ ] **Task 22** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 15)_
23. [ ] **Task 23** — Drop the checks the plugin's changes left behind _(layer: cli)_ _(points: 10)_
24. [ ] **Task 24** — Document how a typed round takes its docs phase _(layer: general)_ _(points: 20)_
25. [ ] **Task 25** — Record the decisions and update the reference documents _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes and the closing steps, the round's closing summary included, still find everything they do themselves, and so do the supervised and semi-autonomous flows."* and *"The documentation says how the documentation phase of a user-review round typed in a terminal runs, and which parts of the round still follow the session's instructions."*

**Derivation entry A — files naming the docs phase, its records, its instruction files or the old hand-over point (command).** Re-run verbatim:

```
git grep -lE "user_review_docs_survey|docs_phase_instructions|commit_calls|Override H|R5d|after .?RG|passed gates|docs phase|documentation phase|doc_targets|needs_review" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal, or name the round's instruction file (command).** Re-run verbatim:

```
git grep -lE "(typed|started) (in|from) a terminal|terminal_walk\.md|user_review_fixes_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round a step of its documentation phase.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md`, `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/dispatch_discipline_instructions.md` | — | A, B | `change` | Task 15 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A | `change` | Task 16 |
| 3 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 17 |
| 4 | `plugin/instructions/docs_phase_instructions.md`, `plugin/agents/docs-writer.md`, `plugin/agents/docs-reviewer.md` | — | A | `change` | Task 19 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 20, which also deletes `plugin/instructions/commit_calls.md`, a file neither entry reaches by its text |
| 6 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A, B | `no-change` | the docs catalog flow |
| 7 | `plugin/instructions/untrusted_input.md` | — | A | `no-change` | where a writer's report goes is the same whoever drives the phase |
| 8 | `plugin/commands/branch-start-plan-autonomous.md` | — | A | `no-change` | a task run, whose documentation phase stays as it is |
| 9 | `plugin/agents/conventions-reviewer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/layer-implementer.md`, `plugin/commands/README.txt`, `plugin/commands/analyze.md`, `plugin/schemas/docs-writer.return.json`, `plugin/schemas/docs-reviewer.return.json` | — | A | `no-change` | name the phase or its documents only, not who runs it |
| 10 | `cli/templates/scripts/flow-walker.sh` (header), `cli/templates/scripts/README.md` | template | A, B | `change` | Task 13 |
| 11 | `cli/templates/state-dir/docs_catalog/README.md`, `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md` | template | A, B | `change` | Task 13 |
| 12 | `cli/templates/scripts/flows/task_docs_survey.graph.json`, `cli/templates/scripts/flows/user_review_docs_survey.graph.json` | template | A | `no-change` | any change would change the digest of every running run; Task 25 records what a description still says |
| 13 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 14 | `cli/templates/scripts/commit-on-branch.sh`, `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/lib/unit-commit-lib.sh` | template | A | `no-change` | paths, subjects and ids that do not change |
| 15 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh`, `cli/templates/scripts/run-test-suite.sh` | template | B | `no-change` | headless runs, the screen, the gates, or the summary the round's session still writes |
| 16 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 17 | `cli/templates/state-dir/clarification_digests/README.md`, and `plan_revisions/README.md`, `run_summaries/README.md`, `scratch/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | closing steps the session keeps, or parts of a round that do not change |
| 18 | `cli/README.md` | — | A | `no-change` | names the graph as a shipped file only |
| 19 | `scripts/flow-walker.sh` | self-adopted | A, B | `change` | Task 21 |
| 20 | `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md` | self-adopted | A, B | `change` | Task 21 |
| 21 | `scripts/commit-on-branch.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh`, `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh`, and the six graphs of rows 12 and 13 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 12 to 15 |
| 22 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 17 |
| 23 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 14 |
| 24 | `docs/instruction-files.md` | — | A, B | `change` | Task 22 |
| 25 | `docs/cli.md` | — | A, B | `change` | Task 24 |
| 26 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 25 |
| 27 | `docs/sandbox-record.md` | — | A | `change` | Task 25: the plain commit form loses its last flow caller |
| 28 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | still true: what `phases.docs` does, and that a typed round gets no end-of-run checks |
| 29 | `docs/development.md`, `docs/remote-execution.md`, `schemas/README.md`, `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of this repository's checks, of jobs, of validated files, of the example run or of what a person types |
| 30 | `docs/converging-plan-reviews.md`, `docs/sandbox-verification.md`, `docs/typecheck-key-decision.md` | — | B | `no-change` | dated records |
| 31 | `devscene-run-report/README.md` | — | A | `no-change` | a docs phase that is off, whoever runs it |
| 32 | `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
