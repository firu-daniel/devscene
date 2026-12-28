# Story: A user-review round typed in a terminal ends on the headless round's graphs

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands a round to the flow host until its improvement observations are committed, apart from the interactive tests. For the clarification digest, the completion check and the round's section of the run summary its session still follows instructions, and makes the commits and ledger ticks itself. A headless round does the same from two graphs and the flow host's code. This story moves these last steps of a typed round onto those graphs. The session then runs the interactive tests, passes on questions and shows the user the result.

**How it works.** The mechanism is the one that already ends a typed task run. The call that commits the observations goes straight on to the digest and the completion. Neither starts an agent.

**What is new against a task run's end.**

- The round has a number. It stays at work until it is finished, so a newer review file waits, also beside a question about the last commit.
- The guard that keeps the user's changes out of the closing files learns to recognise a round's section of the summary.
- What only the session knows of the interactive tests goes into a file for the user, because another session may finish the round.
- With the last session-run closing steps gone, their instruction module, the ledger document's completion check and one verb of the summary command go too.

**What binds every task.**

- Headless runs behave as before. The one exception is a question that only a session can have left at a step's commit.
- Docs catalog runs, typed task runs, a typed round up to its observations, and the supervised and semi-autonomous flows behave as before.
- A typed round still gets no end-of-run checks, and its session still runs the interactive tests from its instructions.
- No graph file changes, because that would change the digest every running round has recorded.
- There is no fallback to the old way and no setting for it.
- Conventions documents are not edited.
- A test case is added only when it proves something no existing case does.

**Ship order.** The flow host and the reporting package ship before `cli`, the first configured layer, because the shipped texts describe a finished command. The flow host's README follows `cli`, whose headers it cites. Two small `cli` test tasks stand around the plugin and maintainer notes, because registered checks hold lists equal that change in different commits.

**Top risks:** The older round's digest or section could be lost to a newer review file or an answered question, which Tasks 2 to 5 prevent and Tasks 10 and 11 prove. A change of the user's could be committed, or the run's own section taken for the user's, which Task 1 prevents and Task 12 proves in both kinds of checkout. The two routes could come apart unnoticed, so Task 8 compares their files, commits and real summary sections.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_end_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Know a round's uncommitted summary section as the run's _(layer: devscene-flow-host)_ _(points: 10)_
2. [x] **Task 2** — Run the round's digest row in a typed round _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Run the round's completion row in a typed round _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Keep the ledger's round at work until it is finished _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — End a typed round from the command _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Carry the shared planted round on to its end _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — End the older typed round suites where they ended before _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Hold the round's end equal on both routes _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Prove that the last steps' observations land once _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Prove which round goes on until the end _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 11** — Prove interruptions, stops and changes of route at the round's end _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove the user's changes survive the round's end _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Let the flow host own the digest's form and the completion check _(layer: devscene-flow-host)_ _(points: 10)_
14. [x] **Task 14** — Remove the summary command's put-back _(layer: devscene-run-report)_ _(points: 10)_
15. [x] **Task 15** — Bring the shipped scripts and texts in line _(layer: cli)_ _(points: 20)_
16. [x] **Task 16** — Document the round's end in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
17. [x] **Task 17** — Let two corpus checks admit the removed digest module _(layer: cli)_ _(points: 5)_
18. [x] **Task 18** — Give the session the round's end instead of its last steps _(layer: plugin)_ _(points: 15)_
19. [x] **Task 19** — Cut the round's fork down to the interactive tests _(layer: plugin)_ _(points: 20)_
20. [x] **Task 20** — Remove the digest's instruction module _(layer: plugin)_ _(points: 10)_
21. [x] **Task 21** — Take the round's end out of the shared modules _(layer: plugin)_ _(points: 15)_
22. [x] **Task 22** — Say in the plugin's flow documents who ends a round _(layer: plugin)_ _(points: 10)_
23. [x] **Task 23** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
24. [x] **Task 24** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 20)_
25. [x] **Task 25** — Hold the two corpus lists exactly again _(layer: cli)_ _(points: 5)_
26. [ ] **Task 26** — Document how a typed round ends _(layer: general)_ _(points: 20)_
27. [ ] **Task 27** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes still find everything they do themselves, and so do the supervised and semi-autonomous flows. No command, instruction or script function that only the session's way of doing these steps used is left, and nothing in the repository still offers or describes one."* and *"The documentation says how a user-review round typed in a terminal ends, and that the interactive tests are the one part that still follows the session's instructions."*

**Derivation entry A — files naming the last steps, their entry, their overrides and module, the check, the summary script or the session's scratch files (command).** Re-run verbatim:

```
git grep -lE "clarification_digest_instructions|Override [JKLM][^A-Za-z]|run-summary\.sh|put-back <branch>|R5c|[Cc]ompletion check|SESSION_ROUND_OBSERVATIONS|session_observations" -- plugin docs cli/templates cli/src cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that speak of a flow typed in a terminal, or name the round's instruction file (command).** Re-run verbatim:

```
git grep -lE "(typed|started) (in|from) a terminal|terminal_walk\.md|user_review_fixes_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed user-review round its digest, its completion check or its summary.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 18 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A | `change` | Task 19 |
| 3 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | A | `change` | Task 19 (D.2), Task 21 (the stop condition) |
| 4 | `plugin/instructions/clarification_digest_instructions.md` | — | A | `change` | Task 20, deleted |
| 5 | `plugin/commands/branch-answer.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 20 |
| 6 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/plan_orchestration_instructions_core.md` | — | A, B | `change` | Task 21 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 22 |
| 8 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | B | `no-change` | the docs catalog flow |
| 9 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/run-summary.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 15 |
| 10 | `cli/templates/state-dir/clarification_digests/README.md`, and `flow_progress/README.md`, `run_summaries/README.md`, `scratch/README.md` in the same folder | template | A, B | `change` | Task 15 |
| 11 | `cli/templates/state-dir/improvement_observations/README.md` | template | A, B | `no-change` | the observations step and the session's notes, which do not change |
| 12 | `cli/templates/state-dir/docs_catalog/README.md`, and `plan_revisions/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md` in the same folder | template | B | `no-change` | parts of a round that do not change |
| 13 | `cli/src/generators/outerLoopScripts.ts` | — | A | `change` | Task 15, a comment |
| 14 | `cli/templates/scripts/flows/user_review_run_complete.graph.json`, `cli/templates/scripts/flows/task_run_complete.graph.json` | template | A | `no-change` | any change would change the digest of every running round; Task 27 records what the round's two descriptions still say |
| 15 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, and `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` in the same folder | template | B | `no-change` | other flows |
| 16 | `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/run-test-suite.sh` | template | A, B | `no-change` | ledger ids and a launcher that stay, headless runs, or the gates |
| 17 | `cli/templates/claude/settings.autonomous.json` | — | A, B | `no-change` | the unattended profile |
| 18 | `scripts/flow-walker.sh`, `scripts/run-summary.sh`, `scripts/prompt-injection-screen.sh` | self-adopted | A, B | `change` | Task 23 |
| 19 | `harness-runs/clarification_digests/README.md`, `harness-runs/flow_progress/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/scratch/README.md` | self-adopted | A, B | `change` | Task 23 |
| 20 | `harness-runs/improvement_observations/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | A, B | `no-change` | as rows 11 and 12 |
| 21 | `scripts/lib/harness-run-lib.sh`, `scripts/autonomous-watcher.sh`, `scripts/run-test-suite.sh`, and the six graphs of rows 14 and 15 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 14 to 16 |
| 22 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 16 |
| 23 | `devscene-run-report/README.md` | — | A | `change` | Task 14 |
| 24 | `docs/instruction-files.md` | — | A, B | `change` | Task 24 |
| 25 | `docs/cli.md` | — | A, B | `change` | Task 26 |
| 26 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text), `docs/watcher.md` | — | A, B | `change` | Task 27 |
| 27 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | B | `no-change` | still true: a typed round gets no end-of-run checks |
| 28 | `docs/development.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of this repository's checks, or of what a person types |
| 29 | `docs/converging-plan-reviews.md`, `docs/sandbox-verification.md`, `docs/structured-agent-returns.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records, or the summary script's `report` verb, which stays |
| 30 | `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/devscene-run-report.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
| 31 | `docs/remote-execution.md` | — | A, B | `change` | Task 27, the sentence on the fork's Override K and the session's Done summary |
