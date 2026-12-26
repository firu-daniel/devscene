# Story: A task run typed in a terminal takes its documentation phase from the headless run's graph

## Context

`/devscene:branch-start-plan-autonomous` hands a run to the flow host until its gates have passed. For the documentation phase its session still follows long instructions: it works out what to survey, keeps the target list, builds the prompts of the documents' writer and reviewer, reads their returns, commits and ticks. A headless run does the same from one graph and the flow host's code. This story moves the typed run's documentation phase onto that graph, up to the ledger entry `Dd`.

**How it works.** The mechanism is the one that already drives a typed run's gates and a docs catalog run. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, prints one action and exits. The call that sees the gates pass goes straight on to the documentation phase, and the run is handed to the session at the first open entry after it.

**What is new.**

- What a headless drive holds in memory between a survey, a document and its review is kept between two calls.
- The user works in the same checkout. The headless steps put back or commit whatever they find at a document's path, in the target list, in the needs-review register and in the review folders. In a typed run they ask first when the change is the user's.
- The session no longer sees the phase's agents return, so the improvement observations take what went wrong from the calls' notes and from committed files.

**What binds every task.**

- A headless run behaves as before, and so do docs catalog runs, user-review rounds and a task run up to its passed gates.
- No graph file changes, because that would change the digest every running task run has recorded.
- Prompts, lists, documents, ticks and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed run.
- The user-review fix flow keeps every instruction it reads, its own documentation phase included.
- There is no fallback to the old way and no setting for it.

**Ship order.** The flow host ships first, although `cli` is the first configured layer, because the shipped texts and the plugin describe the finished command. The catch-all layer is last.

**Top risks:** A change of the user's in the target list or a document could be put back or committed, which Tasks 2 to 4 prevent and Task 10 proves in both kinds of checkout. The guard could take the run's own leftovers for the user's and ask where a headless run goes on, above all after a refused commit or a takeover, which Task 9 covers at every step. The two routes could come apart unnoticed, so Task 8 compares their prompts, files and commits.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_docs_phase_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Keep the docs row's state between two calls _(layer: devscene-flow-host)_ _(points: 10)_
2. [x] **Task 2** — Tell a target list the run wrote from one the user edited _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Name the user's changes the docs phase would touch _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Guard the user's files and the task prompt in the docs phase _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Run the docs row in a typed run _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Drive the docs phase from the command, after the gates _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Carry the planted task run on to the docs phase _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Hold a typed docs phase equal to a headless one _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Prove interruptions, stops and changes of route in the docs phase _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Prove the user's changes survive the docs phase _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Document the typed docs phase in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
12. [ ] **Task 12** — Bring the shipped texts in line _(layer: cli)_ _(points: 10)_
13. [ ] **Task 13** — Hand the session the run after the docs phase _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Take the docs phase out of the orchestration instructions _(layer: plugin)_ _(points: 20)_
15. [ ] **Task 15** — Say in the plugin's flow documents who runs a typed run's docs phase _(layer: plugin)_ _(points: 10)_
16. [ ] **Task 16** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
17. [ ] **Task 17** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
18. [ ] **Task 18** — Document how a typed run takes its docs phase _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the closing steps and the user-review fix flow still find everything they do themselves, that flow's own documentation phase included, and so do the supervised and semi-autonomous flows."* and *"The documentation says how the documentation phase of a task run typed in a terminal runs, and which parts of the run still follow the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or the docs phase's graph (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|branch-start-plan-autonomous|task_docs_survey" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the docs phase, its records or the two instruction files (command).** Re-run verbatim:

```
git grep -lE "docs_phase_instructions|Override H|docs phase|documentation phase|doc_targets|needs_review|plan_orchestration_instructions_autonomous|task_plan_writing_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its documentation phase.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out of A and B because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-plan-autonomous.md` | — | B | `change` | Task 13 |
| 2 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A | `change` | Task 13 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 14 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A, B | `change` | Task 14 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A, B | `change` | Task 15 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A | `change` | Task 15 |
| 7 | `plugin/instructions/docs_phase_instructions.md` | — | B | `no-change` | the session of a user-review round runs the phase from it, and both docs graphs cut their prompts from it |
| 8 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A, B | `no-change` | the docs catalog flow |
| 9 | `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | B | `no-change` | the user-review fix flow, its own documentation phase included |
| 10 | `plugin/instructions/clarification_digest_instructions.md`, `plugin/commands/branch-answer.md` | — | B | `no-change` | cite the clarification channel, whose heading and format stay |
| 11 | `plugin/instructions/untrusted_input.md` | — | B | `no-change` | where a writer's report goes is the same whoever drives the phase |
| 12 | `plugin/agents/docs-writer.md`, `plugin/agents/docs-reviewer.md`, `plugin/schemas/docs-writer.return.json`, `plugin/schemas/docs-reviewer.return.json` | — | B | `no-change` | the agents' work, prompts and returns are the same on both routes |
| 13 | `plugin/agents/conventions-reviewer.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/layer-implementer.md`, `plugin/commands/analyze.md`, `plugin/commands/README.txt` | — | B | `no-change` | name the phase or its documents only, not who runs it |
| 14 | `cli/templates/scripts/flow-walker.sh` (header) | template | A | `change` | Task 12 |
| 15 | `cli/templates/scripts/README.md` | — | A | `change` | Task 12 |
| 16 | `cli/templates/state-dir/docs_catalog/README.md` | template | A, B | `change` | Task 12 |
| 17 | `cli/templates/state-dir/flow_progress/README.md` | template | A, B | `change` | Task 12 |
| 18 | `cli/templates/scripts/flows/task_docs_survey.graph.json` | template | A, B | `no-change` | any change would change the digest of every running task run; its closing sentence on its only reader goes stale, which Task 18 records |
| 19 | `cli/templates/scripts/flows/user_review_docs_survey.graph.json` | template | B | `no-change` | a user-review round's graph, which the run driver alone walks |
| 20 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` | template | A | `no-change` | other parts of a run |
| 21 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/commit-on-branch.sh`, `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/lib/unit-commit-lib.sh` | template | A, B | `no-change` | headless runs, or paths and subjects that do not change |
| 22 | `cli/templates/claude/settings.autonomous.json` | — | A | `no-change` | the unattended profile |
| 23 | `cli/templates/state-dir/clarification_digests/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` | template | A | `no-change` | the closing steps, which stay the session's, or a user-review round |
| 24 | `scripts/flow-walker.sh` | self-adopted | A | `change` | Task 16 |
| 25 | `harness-runs/flow_progress/README.md` | self-adopted | A, B | `change` | Task 16 |
| 26 | `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/commit-on-branch.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh`, and the six graphs of rows 18 to 20 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 18 to 21 |
| 27 | `harness-runs/clarification_digests/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 23 |
| 28 | `scripts/check-command-spelling.sh` | — | A | `no-change` | this repository's own check |
| 29 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 11 |
| 30 | `docs/instruction-files.md` | — | A, B | `change` | Task 17 |
| 31 | `docs/cli.md` | — | A, B | `change` | Task 18 |
| 32 | `docs/watcher.md` | — | A, B | `change` | Task 18 |
| 33 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 18 |
| 34 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | still true: what `phases.docs` and `docs.root` do, and that a typed task run gets no end-of-run checks |
| 35 | `docs/sandbox-record.md` | — | B | `no-change` | the plain commit form still has the docs phase of a user-review round as its caller |
| 36 | `docs/development.md`, `docs/remote-execution.md`, `docs/github-run-control.md`, `schemas/README.md`, `ARCHITECTURE.md`, `README.md` | — | A, B | `no-change` | speak of graph validation, jobs, the example run or what a person types |
| 37 | `docs/converging-plan-reviews.md`, `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/second-runtime-port-decision.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records |
| 38 | `devscene-run-report/README.md` | — | B | `no-change` | a docs phase that is off, whoever runs it |
| 39 | `.claude/context/conventions.md`, `.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
