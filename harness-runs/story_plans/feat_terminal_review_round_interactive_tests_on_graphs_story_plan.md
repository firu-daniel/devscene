# Story: A user-review round typed in a terminal takes its interactive tests from a graph

## Context

`/devscene:branch-start-user-review-fix-autonomous` hands every part of a round to the flow host except the interactive tests. For those its session follows long instructions: it starts the dev server, picks each test, builds the tester's prompt, commits each pass, puts a failed round's results together, has the findings fixed, tests again and ticks the ledger entry `R4`. This story moves all of that but the fixes onto a graph.

**How it works.** A task run typed in a terminal already takes its tests this way. The round uses the same loop, over a graph of its own. Each call runs the flow host until it needs an agent or an answer, prints one action and exits. After a failed test round the call names the list of findings, the session has them fixed by its instructions and issues the first command again.

**What is a round's own.**

- A branch can already hold test rounds of the task run and of earlier user-review rounds. Only those after the commit that began this round's ledger are its own: they alone count, and older folders are never reused.
- Results, questions, answers and observations carry the round's number, so none reaches another round.
- What the user is told at the end is kept in a record, since another session may end the round.

**What binds every task.**

- Task runs, docs catalog runs, the other parts of a typed round and every headless run behave as before. A headless run still marks an open `R4` skipped.
- The supervised and semi-autonomous flows and `/devscene:branch-qa-test` keep every instruction they read.
- What a tester does and returns, and how the tests are configured, does not change.
- The flow host starts no agent session, and one tester runs at a time.
- There is no fallback to the old way and no setting for it.
- A test case is added only for something no other case proves, a task run's cases included.
- Conventions documents are not edited.

**One effect on rounds under way.** The new graph changes the digest a round records, so a round started before the upgrade is asked once whether to go on with the new graphs. That question exists today.

**Ship order.** The graph ships first, because the flow host reads it. The flow host follows. The other `cli` texts, the plugin's instructions and the documentation describe the finished command, so they come after it, with the catch-all layer last.

**Top risks:** An older test round could be counted, reused or overwritten; Task 2 draws the line and Task 15 proves it on a branch that holds such rounds. An answer, a stored result or an observation of another round could count for this one, which Tasks 3 and 4 prevent and Tasks 16 and 18 prove. The shared loop could change a task run, so every task that touches it keeps that suite's expected values as they are.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_review_round_interactive_tests_on_graphs/task_<K>_plan.md`.

1. [ ] **Task 1** — Ship the graph of a round's interactive tests _(layer: cli)_ _(points: 10)_
2. [ ] **Task 2** — Read the test rounds of one user-review round _(layer: devscene-flow-host)_ _(points: 20)_
3. [ ] **Task 3** — Say whose interactive tests are meant _(layer: devscene-flow-host)_ _(points: 15)_
4. [ ] **Task 4** — Note a round's problems and keep what the user is told _(layer: devscene-flow-host)_ _(points: 15)_
5. [ ] **Task 5** — Take the agent-free steps for a round too _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Word a round's questions and heartbeat _(layer: devscene-flow-host)_ _(points: 10)_
7. [ ] **Task 7** — Walk a round's interactive tests _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Give the round's tests their place in the table _(layer: devscene-flow-host)_ _(points: 15)_
9. [ ] **Task 9** — Run the round's tests between its update and its gates _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Print a round's tests, its fixes' list and its report _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Derive three or more failed test rounds at the round's end _(layer: devscene-flow-host)_ _(points: 10)_
12. [ ] **Task 12** — Carry the planted round through its tests _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Bring the suites up to the update in line _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Bring the suites from the gates on in line _(layer: devscene-flow-host)_ _(points: 15)_
15. [ ] **Task 15** — Hold a round's tests to what the session's steps leave _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Prove that a round's interrupted tests go on _(layer: devscene-flow-host)_ _(points: 20)_
17. [ ] **Task 17** — Prove that the user's changes survive a round's tests _(layer: devscene-flow-host)_ _(points: 15)_
18. [ ] **Task 18** — Prove takeovers, observations and the report of a round's tests _(layer: devscene-flow-host)_ _(points: 15)_
19. [ ] **Task 19** — Document a round's tests in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
20. [ ] **Task 20** — Bring the shipped texts in line _(layer: cli)_ _(points: 10)_
21. [ ] **Task 21** — Send the session to the fixes and back _(layer: plugin)_ _(points: 15)_
22. [ ] **Task 22** — Cut the fixes fork down to the fixes of a failed test round _(layer: plugin)_ _(points: 20)_
23. [ ] **Task 23** — Take a round's tests out of the shared modules _(layer: plugin)_ _(points: 10)_
24. [ ] **Task 24** — Say in the flow documents who runs a round's tests _(layer: plugin)_ _(points: 10)_
25. [ ] **Task 25** — Update this repository's own copies and its graph check _(layer: general)_ _(points: 10)_
26. [ ] **Task 26** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 15)_
27. [ ] **Task 27** — Document how a typed round takes its interactive tests _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do, the fixes of a failed round included, and no longer describe steps the graph owns. The supervised and semi-autonomous flows and `/devscene:branch-qa-test` still find everything they do themselves."* and *"The documentation says how the interactive tests of a user-review round typed in a terminal run, and that the fixes still follow the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, the round's command, its files or its hand-over (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|next: R4|branch-start-user-review-fix-autonomous|user_review_fixes_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the interactive tests, their entry, helpers or records (command).** Re-run verbatim:

```
git grep -lE "[Ii]nteractive[ -]tests?|(^|[^A-Za-z0-9])R4([^0-9A-Za-z]|$)|(find-free-port|poll-dev-server)\.sh|session_observations|session_report|qa_reviews" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a user-review round a step of its interactive tests.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 21 |
| 2 | `plugin/instructions/terminal_walk.md` | — | the module A's pattern names | `change` | Task 21 |
| 3 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` | — | A, B | `change` | Task 22 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 23 |
| 5 | `plugin/instructions/dispatch_discipline_instructions.md` | — | no entry reaches it; it sets when a phase's record is written | `change` | Task 23 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`, `plugin/scripts/README.md`, `plugin/scripts/find-free-port.sh`, `plugin/scripts/poll-dev-server.sh` | — | A, B | `change` | Task 24 |
| 7 | `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/user_review_fixes_instructions_core.md`, `plugin/instructions/qa_test_instructions.md`, `plugin/instructions/review_files.md` | — | B | `no-change` | the semi-autonomous and supervised flows run these steps from them, and the tester's prompt is cut from the first |
| 8 | `plugin/instructions/docs_orchestration_instructions_autonomous.md`, `plugin/commands/branch-start-plan-autonomous.md` | — | A, B | `no-change` | a docs catalog run and a task run |
| 9 | `plugin/commands/analyze.md`, `plugin/commands/branch-pause.md`, `plugin/commands/branch-qa-test.md`, `plugin/commands/branch-start-plan.md` | — | B | `no-change` | supervised commands, and facts that do not change |
| 10 | `plugin/agents/README.txt`, `plugin/agents/qa-tester.md`, `plugin/agents/qa-tester-mobile-maestro.md`, `plugin/agents/qa-tester-mobile-mcp.md`, `plugin/agents/ui-tests-plan-reviewer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/hooks/allow-qa-credentials-read.sh`, `plugin/samples/README.md`, `plugin/samples/sample_task_plan.md`, `plugin/scripts/kill-dev-server.sh`, `plugin/scripts/release-qa-user.sh`, `plugin/scripts/reserve-qa-user.sh` | — | B | `no-change` | what the tester does and returns, how tests are planned, and helpers whose callers stay |
| 11 | `cli/templates/scripts/README.md` | template | A, B | `change` | Task 1 |
| 12 | `cli/templates/scripts/flow-walker.sh` | template | A, B | `change` | Task 20 |
| 13 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/qa_reviews/README.md`, `cli/templates/state-dir/scratch/README.md` | template | A, B | `change` | Task 20 |
| 14 | `cli/templates/state-dir/README.md`, and `clarification_digests/README.md`, `docs_catalog/README.md`, `plan_revisions/README.md`, `qa_review_point_reviews/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plan_reviews/README.md`, `ui_test_plans/README.md` in the same folder | template | A, B | `no-change` | other steps, or files that stay as they are whoever writes them |
| 15 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_interactive_test_fixes.graph.json`, `task_interactive_tests.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` | template | A, B | `no-change` | other flows; an edit would change their runs' digests |
| 16 | `cli/templates/scripts/autonomous-watcher.sh`, `commit-on-branch.sh`, `lib/harness-run-lib.sh`, `lib/unit-commit-lib.sh`, `prompt-injection-screen.sh`, `remote-run.sh`, `run-summary.sh`, `run-test-suite.sh`, `start-dev-server.sh` in the same folder | template | A, B | `no-change` | headless runs, and scripts whose behaviour and text stay true |
| 17 | `cli/templates/claude/CLAUDE.md`, `cli/templates/claude/README.md`, `cli/templates/claude/context/docs-catalog.md`, `cli/templates/claude/context/presentation.md`, `cli/templates/claude/qa-accounts.env.example`, `cli/templates/claude/qa_test_scenarios.md`, `cli/templates/claude/settings.autonomous.json`, `cli/templates/claude/settings.autonomous.qa.json`, `cli/templates/repo/README.md`, `cli/templates/repo/gitignore.qa`, `cli/templates/repo/mcp.json` | template | A, B | `no-change` | how the tests and the browser are configured |
| 18 | `scripts/flow-walker.sh`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md` | self-adopted | A, B | `change` | Task 25 |
| 19 | `scripts/autonomous-watcher.sh`, `scripts/commit-on-branch.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/unit-commit-lib.sh`, `scripts/prompt-injection-screen.sh`, `scripts/remote-run.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh`, and the six graphs of row 15 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 15 and 16 |
| 20 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 14 |
| 21 | `scripts/check-command-spelling.sh`, and `core.sh`, `legs-loopback.sh`, `legs-refresh.sh`, `legs-wrappers.sh` in `scripts/lib/sandbox-probe/` | — | A, B | `no-change` | this repository's own checks and probes, where `R4` is another thing's name |
| 22 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 19 |
| 23 | `devscene-run-report/README.md` | — | A | `no-change` | the summary reads the same committed files |
| 24 | `docs/development.md` | — | A, B | `change` | Task 25, the list of graphs under Gate 3 |
| 25 | `docs/instruction-files.md` | — | A, B | `change` | Task 26 |
| 26 | `docs/cli.md`, `docs/watcher.md`, `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 27 |
| 27 | `docs/analyze.md`, `docs/config.md`, `schemas/devscene.config.schema.json`, `schemas/negative/README.md` | — | A, B | `no-change` | what a key means and how the tests are configured |
| 28 | `docs/converging-plan-reviews.md`, `docs/github-integration-research.md`, `docs/github-run-control.md`, `docs/outer-loop-verification.md`, `docs/paid-team-layer-research.md`, `docs/remote-execution.md`, `docs/sandbox-record.md`, `docs/sandbox-verification.md`, `docs/team-accounts-research.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records and research, or text on headless runs and jobs |
| 29 | `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | say that the tests exist and what a person types |
| 30 | `.claude/context/cli.md`, `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/devscene-run-report.md`, `.claude/context/docs-retrieval.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
