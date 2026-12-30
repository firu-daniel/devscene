# Story: A user-review round typed in a terminal has its interactive-test findings fixed from a graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` leaves one part of a round to its session: having the findings of a failed round of interactive tests fixed. The flow host commits the list and ends its call. The session then follows long instructions, commits each fix with every changed file in the repository, and has to start the flow host again. This story moves that part onto a graph, so that one series of calls drives the round from its start to its end.

**How it works.** The loop that already makes the round's other fixes, with a review in each layer, also takes a failed test round's list. It gets a graph and a row of its own in the round's table, between the interactive tests and the gates. The tests' graph stays the loop over the test rounds: it decides whether to test, to have a list fixed or to ask the user first. A task run already takes turns between the same two parts.

**What the user notices.** No call ends before the round is over, stopped or asking. A change of theirs is left out of these commits as in the round's other fixes. Questions, STOP, PAUSE and interruptions work as they do there too.

**What binds every task.**

- The session starts every implementer and every reviewer as its own sub-agent.
- Task runs, docs catalog runs, the other parts of a typed round and headless runs behave as before. A headless run starts none of these fixes.
- The supervised and semi-autonomous flows and `/devscene:branch-qa-test` keep every instruction they read.
- What a tester does and returns, and how a test round is counted, does not change.
- There is no fallback to the old way and no setting for it.
- A test case is added only for a behaviour no other case proves, those of the round's other fixes and of a task run's test fixes included.
- Conventions documents are not edited.

**One effect on rounds under way.** The new graph changes the digest a round records, so a round started before the upgrade is asked once whether to go on with the new graphs. That question exists today.

**Ship order.** The graph ships first, because the flow host reads it. The flow host follows. The shipped texts, the plugin's instructions and the documentation describe the finished command, so they come after it, with the catch-all layer last.

**Top risks:** A review or an answer of one finding could count for the same number in another test round or another user-review round; Task 2 gives each its own name and folder, and Tasks 12 and 13 prove it. The observations could report one problem twice, or lose a session's note, which Task 7 decides and Task 15 proves. Deleting two instruction files could take something another flow reads, which Tasks 18 to 22 guard with their searches.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_interactive_test_fixes_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the graph of a round's test fixes _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Describe a failed test round's list as a reviewed row _(layer: devscene-flow-host)_ _(points: 10)_
3. [x] **Task 3** — Let the reviewed loop take answers by a row's own names _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Hold the new graph to its documents _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Run the fixes between two test rounds _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Let a headless run clear away an interrupted test fix _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Derive what went wrong in these fixes at the round's end _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Play the fixes' agents in the planted rounds _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Drop the hand-over from what a call prints _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Take the hand-over out of the suites' stand-in _(layer: devscene-flow-host)_ _(points: 10)_
11. [x] **Task 11** — Bring the round's other suites in line _(layer: devscene-flow-host)_ _(points: 15)_
12. [x] **Task 12** — Hold the fixes to what the session's steps leave _(layer: devscene-flow-host)_ _(points: 20)_
13. [x] **Task 13** — Prove that a round's interrupted test fixes go on _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Prove that the user's changes survive these fixes _(layer: devscene-flow-host)_ _(points: 10)_
15. [x] **Task 15** — Prove takeovers and observations of these fixes _(layer: devscene-flow-host)_ _(points: 20)_
16. [x] **Task 16** — Document the fixes in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
17. [x] **Task 17** — Bring the shipped texts in line _(layer: cli)_ _(points: 15)_
18. [x] **Task 18** — Free the corpus suites from the fixes fork _(layer: cli)_ _(points: 10)_
19. [ ] **Task 19** — Cut the session's instructions down to its own part _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Take the session's fixes out of the shared modules _(layer: plugin)_ _(points: 15)_
21. [ ] **Task 21** — Say in the flow documents who makes the fixes _(layer: plugin)_ _(points: 10)_
22. [ ] **Task 22** — Delete the two instruction files and update this repository's own copies _(layer: general)_ _(points: 20)_
23. [ ] **Task 23** — Correct the maintainer notes and the gate's list of graphs _(layer: general)_ _(points: 15)_
24. [ ] **Task 24** — Tell the user how the fixes run _(layer: general)_ _(points: 15)_
25. [ ] **Task 25** — Record the decision and correct the operator documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The instructions of a user-review round typed in a terminal hold only what its session itself has to do, and no longer describe how to fix the findings of a test round. The supervised and semi-autonomous flows and `/devscene:branch-qa-test` still find everything they do themselves."* and *"The documentation says how these fixes run, and nothing still says that the session of an autonomous flow typed in a terminal makes them."*

**Derivation entry A — files that speak of a flow typed in a terminal, the round's command, its hand-over or the two deleted files (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|next: R4|branch-start-user-review-fix-autonomous|user_review_fixes_instructions_autonomous|improvement_observations_instructions" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" harness-runs/improvement_suggestions.md README.md ARCHITECTURE.md llms.txt devscene.config.json devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the interactive tests, their entry, their fixes or the session's records (command).** Re-run verbatim:

```
git grep -lE "[Ii]nteractive[ -]tests?|(^|[^A-Za-z0-9])R4([^0-9A-Za-z]|$)|session_observations|session_report|PAUSE_PROGRESS|QA (fix|finding)|user_review_ui_test_plan\.graph\.json" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" harness-runs/improvement_suggestions.md README.md ARCHITECTURE.md llms.txt devscene.config.json devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a user-review round a step of these fixes.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, `plugin/instructions/terminal_walk.md` | — | A, B; the last is the module A's pattern names | `change` | Task 19 |
| 2 | `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/improvement_observations_instructions.md` | — | A, B | `change` | Task 22, deleted with their entries in the lists of `docs/instruction-files.md` |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/dispatch_discipline_instructions.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 20 |
| 4 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 21 |
| 5 | `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/user_review_fixes_instructions_core.md`, `plugin/instructions/unit_loop_core.md`, `plugin/instructions/review_files.md` | — | B | `no-change` | the semi-autonomous flows run Phase E and row `E.3` from them, and the agents' prompts are cut from the first |
| 6 | `plugin/instructions/docs_orchestration_instructions_autonomous.md`, `plugin/commands/branch-start-plan-autonomous.md`, `plugin/commands/analyze.md`, `plugin/commands/branch-pause.md`, `plugin/commands/branch-qa-test.md`, `plugin/commands/branch-start-plan.md` | — | A, B | `no-change` | other flows, and facts that do not change |
| 7 | `plugin/agents/README.txt`, `plugin/agents/qa-tester.md`, `plugin/agents/qa-tester-mobile-maestro.md`, `plugin/agents/qa-tester-mobile-mcp.md`, `plugin/agents/ui-tests-plan-reviewer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/hooks/allow-qa-credentials-read.sh`, `plugin/samples/README.md`, `plugin/samples/sample_task_plan.md`, `plugin/scripts/README.md`, `plugin/scripts/find-free-port.sh`, `plugin/scripts/poll-dev-server.sh`, `plugin/scripts/release-qa-user.sh`, `plugin/scripts/reserve-qa-user.sh` | — | A, B | `no-change` | what the tester does and returns, how tests are planned, and helpers whose callers stay |
| 8 | `cli/templates/scripts/flows/user_review_interactive_tests.graph.json` | template | A, B | `change` | Task 1, its description alone |
| 9 | `cli/templates/scripts/README.md`, `cli/templates/scripts/flow-walker.sh` | template | A, B | `change` | Task 17; the graph's name in the first is Task 1's |
| 10 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/improvement_suggestions.md`, `cli/templates/state-dir/qa_reviews/README.md`, `cli/templates/state-dir/qa_review_point_reviews/README.md`, `cli/templates/state-dir/scratch/README.md` | template | A, B | `change` | Task 17 |
| 11 | `cli/templates/state-dir/README.md`, and `clarification_digests/README.md`, `docs_catalog/README.md`, `plan_revisions/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plan_reviews/README.md`, `ui_test_plans/README.md` in the same folder | template | A, B | `no-change` | other steps, or files that stay as they are whoever makes the fixes |
| 12 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_interactive_test_fixes.graph.json`, `task_interactive_tests.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` | template | A, B | `no-change` | other flows; an edit would change their runs' digests |
| 13 | `cli/templates/scripts/autonomous-watcher.sh`, `lib/harness-run-lib.sh`, `lib/unit-commit-lib.sh`, `prompt-injection-screen.sh`, `remote-run.sh`, `run-summary.sh`, `run-test-suite.sh` in the same folder | template | A, B | `no-change` | headless runs, and scripts whose behaviour and text stay true |
| 14 | `cli/README.md`, `cli/templates/claude/CLAUDE.md`, `cli/templates/claude/README.md`, `cli/templates/claude/context/docs-catalog.md`, `cli/templates/claude/context/presentation.md`, `cli/templates/claude/qa-accounts.env.example`, `cli/templates/claude/qa_test_scenarios.md`, `cli/templates/claude/settings.autonomous.json`, `cli/templates/claude/settings.autonomous.qa.json`, `cli/templates/repo/README.md`, `cli/templates/repo/gitignore.qa`, `cli/templates/repo/mcp.json` | template | A, B | `no-change` | how the tests and the browser are configured; the first names no graph of the interactive tests |
| 15 | `scripts/flow-walker.sh`, `scripts/flows/user_review_interactive_tests.graph.json`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md`, `harness-runs/improvement_suggestions.md` | self-adopted | A, B | `change` | Task 22 |
| 16 | `scripts/autonomous-watcher.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh`, `scripts/prompt-injection-screen.sh`, `scripts/remote-run.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh`, and the six graphs of row 12 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 12 and 13 |
| 17 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 11 |
| 18 | `scripts/check-command-spelling.sh`; `core.sh`, `grade-state.sh`, `plants.sh` in `scripts/lib/gate12-sandbox-round/`; `core.sh`, `legs-loopback.sh`, `legs-refresh.sh`, `legs-wrappers.sh` in `scripts/lib/sandbox-probe/` | — | A, B | `no-change` | this repository's own checks and probes |
| 19 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 16 |
| 20 | `devscene-run-report/README.md` | — | A | `no-change` | the summary reads the same committed files |
| 21 | `docs/instruction-files.md`, `docs/development.md` | — | A, B | `change` | Task 23; the lists of citers in the first are Task 22's |
| 22 | `docs/cli.md` | — | A, B | `change` | Task 24 |
| 23 | `docs/watcher.md`, `docs/remote-execution.md`, `docs/flow-graph-walker.md` (a new dated section; older ones keep their text) | — | A, B | `change` | Task 25 |
| 24 | `docs/analyze.md`, `docs/config.md`, `schemas/devscene.config.schema.json`, `schemas/negative/README.md` | — | A, B | `no-change` | what a key means and how the tests are configured |
| 25 | `docs/converging-plan-reviews.md`, `docs/github-integration-research.md`, `docs/github-run-control.md`, `docs/outer-loop-verification.md`, `docs/paid-team-layer-research.md`, `docs/sandbox-record.md`, `docs/sandbox-verification.md`, `docs/team-accounts-research.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records and research, or text on headless runs and jobs |
| 26 | `README.md` | — | A, B | `change` | Task 22, its link to the deleted observations module |
| 27 | `ARCHITECTURE.md` | — | A, B | `no-change` | says that the tests exist and what a person types |
| 28 | `.claude/context/cli.md`, `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/devscene-run-report.md`, `.claude/context/docs-retrieval.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
