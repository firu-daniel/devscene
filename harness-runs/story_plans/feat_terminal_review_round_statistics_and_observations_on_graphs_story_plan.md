# Story: A user-review round typed in a terminal takes its statistics and observations from the headless round's graphs

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round to the flow host until its documentation phase is over, apart from the interactive tests. For the branch statistics and the improvement observations its session still follows instructions: it starts the statistics agent, fetches what the flow host noticed, derives more from committed files, writes, commits and ticks. A headless round does the same from two graphs and the flow host's code. This story moves both steps of a typed round onto those graphs, up to the ledger entry `R5o`.

**How it works.** The mechanism is the one that already drives a typed task run's closing steps. The call that ends the documentation phase goes straight on to the statistics, whose writer is the only agent of the two steps. The call that takes its return also writes and commits the observations. The session gets the round back at the first open entry after `R5o`.

**What is new against a task run's closing steps.**

- Both steps belong to one numbered round. The ledger's round stays at work until `R5o` is committed, also beside a newer review file.
- The round's derived observations stand under a label of their own, which no record holds, so what an interrupted step left has to be recognised from the committed files.
- The session notes the interactive tests in a file named for the round, so no other round can take the notes.
- The separate call that fetched the flow host's entries goes, with everything that served it.

**What binds every task.**

- Headless runs behave as before, apart from taking over notes a session left. Docs catalog runs, typed task runs, a typed round up to its documents, and the supervised and semi-autonomous flows behave as before.
- No graph file changes, because that would change the digest every running round has recorded.
- Prompts, files, ticks and commits come from the same functions on both routes, and the flow host starts no agent session in a typed round.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.
- A test case is added only when it proves something no existing case does.

**Ship order.** The flow host ships before `cli`, the first configured layer, because the shipped texts describe a finished command. Its README follows `cli`, whose header it cites. Two small `cli` test tasks stand around the plugin and maintainer notes, because a registered check holds two lists equal that change in different commits.

**Top risks:** Observations could be lost, doubled or given to another round, which Tasks 1, 4 and 5 prevent and Task 8 proves. A change of the user's could be committed, or the run's own leftovers taken for the user's, which Task 2 prevents and Task 13 proves in both kinds of checkout. The two routes could come apart unnoticed, so Task 11 compares their prompts, files and commits.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_statistics_and_observations_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Take over a round's notes of the interactive tests _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Tell the user's changes in a round's two files from the run's _(layer: devscene-flow-host)_ _(points: 20)_
3. [x] **Task 3** — Run the round's statistics row in a typed round _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Run the round's observations row in a typed round _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Drive a typed round through its observations _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Carry the shared planted round on to its observations _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — End the older typed round suites where they ended before _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Prove that a round's observations land once _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Remove the call that fetched the observations _(layer: devscene-flow-host)_ _(points: 15)_
10. [ ] **Task 10** — Prove which round is at work and where it goes on _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Hold the two typed steps equal to the headless ones _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Prove interruptions, stops and changes of route in the two steps _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Prove the user's changes survive the two steps _(layer: devscene-flow-host)_ _(points: 15)_
14. [ ] **Task 14** — Bring the shipped script and texts in line _(layer: cli)_ _(points: 20)_
15. [ ] **Task 15** — Document the two typed steps in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Let the main-checkout check admit the cut observations module _(layer: cli)_ _(points: 5)_
17. [ ] **Task 17** — Take the two steps out of the round's instructions _(layer: plugin)_ _(points: 20)_
18. [ ] **Task 18** — Hand the session the round after its observations _(layer: plugin)_ _(points: 10)_
19. [ ] **Task 19** — Cut the observations module to what a session notes _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Take the two steps out of the shared autonomous modules _(layer: plugin)_ _(points: 10)_
21. [ ] **Task 21** — Say in the plugin's flow documents who runs the two steps _(layer: plugin)_ _(points: 10)_
22. [ ] **Task 22** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
23. [ ] **Task 23** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 15)_
24. [ ] **Task 24** — Hold the main-checkout list exactly again _(layer: cli)_ _(points: 5)_
25. [ ] **Task 25** — Document how a typed round takes the two steps _(layer: general)_ _(points: 20)_
26. [ ] **Task 26** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The session no longer needs a call of its own to fetch what the flow host noticed, and nothing in the repository still offers or describes one."*, *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes, the clarification digest and the end of the round, its closing summary included, still find everything they do themselves, and so do the supervised and semi-autonomous flows."* and *"The documentation says how the statistics and the observations of a user-review round typed in a terminal run, and which parts of the round still follow the session's instructions."*

**Derivation entry A — files naming the fetching call, the two steps, their entries, graphs, overrides or notes, or the old hand-over point (command).** Re-run verbatim:

```
git grep -lE "flow-walker\.sh observations|improvement_observations_instructions|user_review_(branch_statistics|improvement_observations)|R5d|R5s|R5o|Override [DI][^A-Za-z]|session_observations" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal, or name the round's instruction file (command).** Re-run verbatim:

```
git grep -lE "(typed|started) (in|from) a terminal|terminal_walk\.md|user_review_fixes_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round its statistics or observations step.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_core.md` | — | A | `change` | Task 17 |
| 2 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 18 |
| 3 | `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/clarification_digest_instructions.md` | — | A | `change` | Task 19 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 20 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 21 |
| 6 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 7 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 14 |
| 8 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/scratch/README.md` | template | A, B | `change` | Task 14 |
| 9 | `cli/templates/state-dir/improvement_suggestions.md` | template | A | `no-change` | triage, which cites the entry format and the categories; both stay |
| 10 | `cli/templates/state-dir/docs_catalog/README.md` | template | A, B | `no-change` | the documentation phase, which does not change |
| 11 | `cli/templates/state-dir/clarification_digests/README.md`, and `plan_revisions/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | steps the session keeps, or parts of a round that do not change |
| 12 | `cli/templates/scripts/flows/user_review_branch_statistics.graph.json`, `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`, `cli/templates/scripts/flows/user_review_docs_survey.graph.json` | template | A | `no-change` | any change would change the digest of every running round; Task 26 records what two descriptions still say |
| 13 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 14 | `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-summary.sh`, `cli/templates/scripts/run-test-suite.sh` | template | A, B | `no-change` | ledger ids that stay, headless runs, the screen, the gates, or the summary the round's session still writes |
| 15 | `cli/templates/claude/settings.autonomous.json` | — | B | `no-change` | the unattended profile |
| 16 | `cli/README.md`, `schemas/README.md` | — | A | `no-change` | name the graphs as shipped or validated files only |
| 17 | `scripts/flow-walker.sh` | self-adopted | A, B | `change` | Task 22 |
| 18 | `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md` | self-adopted | A, B | `change` | Task 22 |
| 19 | `scripts/lib/harness-run-lib.sh`, `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh`, and the seven graphs of rows 12 and 13 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 12 to 14 |
| 20 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | B | `no-change` | as row 11 |
| 21 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 15 |
| 22 | `docs/instruction-files.md` | — | A, B | `change` | Task 23 |
| 23 | `docs/cli.md` | — | A, B | `change` | Task 25 |
| 24 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 26 |
| 25 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | B | `no-change` | still true: a typed round gets no end-of-run checks |
| 26 | `docs/development.md`, `docs/remote-execution.md`, `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of this repository's checks, of jobs, of the triage ledger or of what a person types |
| 27 | `docs/converging-plan-reviews.md`, `docs/sandbox-verification.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records |
| 28 | `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
| 29 | `.claude/context/conventions.md` | — | A | `no-change` | conventions document; it cites **The match's one case rule.**, which stays |
