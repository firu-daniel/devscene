# Story: A task run typed in a terminal takes its interactive tests from a graph

## Context

`/devscene:branch-start-plan-autonomous` hands every part of a run to the flow host except the interactive tests. For those its session still follows long instructions: it starts the dev server, picks each test, builds the tester's prompt, commits each pass, puts a failed round's results together, has the findings fixed and tests again. This story moves all of that but the fixes onto a new graph, up to the ledger entry `E`.

**How it works.** The mechanism is the one that already drives a typed run's reviews and gates. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, prints one action and exits.

**What is new.**

- The flow host starts and stops the dev server, which outlives the call that started it. It runs without a sandbox, because the user is present.
- A round collects every result before it is decided. A failed round's findings are committed as one list. The run is then handed to the session, which fixes them and issues the first command again.
- From the third failed round on, the user is asked before the findings are fixed.

**What binds every task.**

- Headless runs, docs catalog runs, user-review rounds, and the other parts of a typed task run behave as before. A headless run still marks open interactive tests skipped.
- The supervised and semi-autonomous flows keep every instruction they read.
- The flow host starts no agent session in a typed run, and one tester runs at a time.
- There is no fallback to the old way and no setting for it.
- A test case is added only for a behaviour no other case proves.
- Conventions documents are not edited.

**One effect on runs under way.** The new graph changes the digest a task run records, so a run started before the upgrade is asked once whether to continue on the new graphs. That question exists today.

**Ship order.** One plugin heading and the graph ship first, because the flow host reads both. The flow host follows, then one small change to the run report package, which shares a file name with it. The shipped texts, the plugin's instructions and the documentation describe the finished command, so they come after it, with the catch-all layer last.

**Top risks:** The flow host could stop a process that is not the run's, or leave a server behind after a cut session; Task 5 decides whose a process is, and Task 21 proves it. A leftover of an interrupted tester or a change of the user's could reach a commit, which Tasks 8 and 11 prevent and Tasks 20 and 22 prove. The new route could leave other ticks, files or commits than the session's steps do, so Task 19 holds it to literals of those steps.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_interactive_tests_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Give the tester's prompt a heading of its own _(layer: plugin)_ _(points: 5)_
2. [ ] **Task 2** — Ship the graph of the interactive tests _(layer: cli)_ _(points: 20)_
3. [ ] **Task 3** — Read the test rounds a branch holds _(layer: devscene-flow-host)_ _(points: 15)_
4. [ ] **Task 4** — Keep a round's results between two calls _(layer: devscene-flow-host)_ _(points: 15)_
5. [ ] **Task 5** — Know the run's own dev server and stop only that _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Start the dev server and wait for its answer _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Put a failed round's findings into one list _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Hand out one tester and take its return _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Commit a passed test and tick `E` from the host _(layer: devscene-flow-host)_ _(points: 10)_
10. [ ] **Task 10** — Note what went wrong in the tests _(layer: devscene-flow-host)_ _(points: 10)_
11. [ ] **Task 11** — Take the steps of a round that need no agent _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Ask the user when the tests cannot go on _(layer: devscene-flow-host)_ _(points: 15)_
13. [ ] **Task 13** — Walk the interactive tests in a typed run _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Hold the new graph to its documents _(layer: devscene-flow-host)_ _(points: 15)_
15. [ ] **Task 15** — Run the tests between the reviews and the gates _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Hand a failed round's fixes to the session _(layer: devscene-flow-host)_ _(points: 15)_
17. [ ] **Task 17** — Plant a dev server and a tester for the suites _(layer: devscene-flow-host)_ _(points: 15)_
18. [ ] **Task 18** — Carry the planted task run through its tests _(layer: devscene-flow-host)_ _(points: 20)_
19. [ ] **Task 19** — Hold the tests to what the session's steps leave _(layer: devscene-flow-host)_ _(points: 20)_
20. [ ] **Task 20** — Prove that interrupted tests go on _(layer: devscene-flow-host)_ _(points: 20)_
21. [ ] **Task 21** — Prove that no server is left and no other one stopped _(layer: devscene-flow-host)_ _(points: 20)_
22. [ ] **Task 22** — Prove that the user's changes survive the tests _(layer: devscene-flow-host)_ _(points: 15)_
23. [ ] **Task 23** — Prove takeovers and the observations of the tests _(layer: devscene-flow-host)_ _(points: 15)_
24. [ ] **Task 24** — Document the typed tests in the flow host's README _(layer: devscene-flow-host)_ _(points: 15)_
25. [ ] **Task 33** — Take the merged index's name from its one owner _(layer: devscene-run-report)_ _(points: 5)_
26. [ ] **Task 25** — Bring the shipped texts in line _(layer: cli)_ _(points: 10)_
27. [ ] **Task 26** — Send the session to the fixes and back _(layer: plugin)_ _(points: 15)_
28. [ ] **Task 27** — Cut the orchestration fork down to the fixes _(layer: plugin)_ _(points: 20)_
29. [ ] **Task 28** — Take the tests out of the shared autonomous modules _(layer: plugin)_ _(points: 15)_
30. [ ] **Task 29** — Say in the flow documents who runs the tests _(layer: plugin)_ _(points: 10)_
31. [ ] **Task 30** — Update this repository's own copies and its graph check _(layer: general)_ _(points: 10)_
32. [ ] **Task 31** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
33. [ ] **Task 32** — Document how a typed run takes its interactive tests _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do, the fixes of a failed round included, and no longer describe steps the graph owns. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` and the user-review fix flow still find everything they do themselves."* and *"The documentation says how the interactive tests of a task run typed in a terminal run, and that the fixes still follow the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or its hand-over (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|next: E|branch-start-plan-autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the interactive tests, their steps, helpers or records (command).** Re-run verbatim:

```
git grep -lE "Phase E([^a-z]|$)|[Ii]nteractive[ -]tests?|E\.[0-4] |ui_test_pass|(find-free-port|poll-dev-server|kill-dev-server)\.sh|session_observations|qa_reviews" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its interactive tests.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | B | `change` | Task 1, one heading; the text stays, since the semi-autonomous flow and the user-review flow run Phase E and the tester's prompt is cut from it |
| 2 | `plugin/commands/branch-start-plan-autonomous.md`, `plugin/instructions/task_plan_writing_instructions_autonomous.md`, `plugin/instructions/terminal_walk.md` | — | A, B; the last is the module A's pattern names | `change` | Task 26 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 27 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md`, `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/dispatch_discipline_instructions.md` | — | A, B; no entry reaches the last, which sets when a phase's record is written | `change` | Task 28 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 29 |
| 6 | `plugin/scripts/README.md`, `plugin/scripts/find-free-port.sh`, `plugin/scripts/poll-dev-server.sh` | — | B | `change` | Task 29: the flow host calls the two scripts too |
| 7 | `plugin/scripts/kill-dev-server.sh`, `plugin/scripts/release-qa-user.sh`, `plugin/scripts/reserve-qa-user.sh` | — | B | `no-change` | their callers stay: the other flows' sessions, and the tester |
| 8 | `plugin/instructions/unit_loop_core.md`, `plugin/instructions/mode_contract.md`, `plugin/instructions/review_files.md` | — | B | `no-change` | row `E.3` stays the session's in every flow; the rest states facts that do not change |
| 9a | `plugin/instructions/qa_test_instructions.md` | — | B | `change` | Task 1, the step number in one citation |
| 9 | `plugin/commands/branch-qa-test.md`, `plugin/commands/branch-start-plan.md`, `plugin/commands/branch-implement-user-review-semi-autonomous.md`, `plugin/commands/branch-pause.md`, `plugin/commands/analyze.md` | — | B | `no-change` | the supervised and semi-autonomous flows, and facts that do not change |
| 10 | `plugin/commands/branch-start-user-review-fix-autonomous.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_core.md` | — | A, B | `no-change` | the user-review flow, whose session still runs its tests |
| 11 | `plugin/agents/README.txt`, `plugin/agents/qa-tester.md`, `plugin/agents/qa-tester-mobile-maestro.md`, `plugin/agents/qa-tester-mobile-mcp.md`, `plugin/agents/ui-tests-plan-reviewer.md`, `plugin/agents/ui-tests-plan-writer.md`, `plugin/hooks/allow-qa-credentials-read.sh`, `plugin/samples/README.md`, `plugin/samples/sample_task_plan.md` | — | B | `no-change` | what the tester does and returns, and how tests are planned, does not change |
| 12 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A | `no-change` | the docs catalog flow |
| 13 | `cli/templates/scripts/flow-walker.sh`, `cli/templates/scripts/README.md` | template | A, B | `change` | Task 25; the README's graph row is Task 2's |
| 14 | `cli/templates/state-dir/flow_progress/README.md`, `cli/templates/state-dir/improvement_observations/README.md`, `cli/templates/state-dir/qa_reviews/README.md`, `cli/templates/state-dir/scratch/README.md` | template | A, B | `change` | Task 25 |
| 15 | `cli/templates/state-dir/README.md`, and `clarification_digests/README.md`, `docs_catalog/README.md`, `plan_revisions/README.md`, `qa_review_point_reviews/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plan_reviews/README.md`, `ui_test_plans/README.md` in the same folder | template | A, B | `no-change` | other steps, other flows, or files that stay as they are whoever writes them |
| 16 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` | template | A | `no-change` | other steps, and an edit would change more digests than the new graph does |
| 17 | `cli/templates/scripts/autonomous-watcher.sh`, `commit-on-branch.sh`, `lib/unit-commit-lib.sh`, `prompt-injection-screen.sh`, `remote-run.sh`, `run-summary.sh`, `run-test-suite.sh`, `start-dev-server.sh` in the same folder | template | A, B | `no-change` | headless runs, and scripts whose behaviour and text stay true |
| 18 | `cli/templates/claude/CLAUDE.md`, `cli/templates/claude/README.md`, `cli/templates/claude/context/conventions.md`, `cli/templates/claude/context/docs-catalog.md`, `cli/templates/claude/context/presentation.md`, `cli/templates/claude/qa-accounts.env.example`, `cli/templates/claude/qa_test_scenarios.md`, `cli/templates/claude/settings.autonomous.json`, `cli/templates/claude/settings.autonomous.qa.json`, `cli/templates/repo/README.md`, `cli/templates/repo/gitignore.qa`, `cli/templates/repo/mcp.json` | template | A, B | `no-change` | how the tests and the browser are configured, which this branch leaves alone |
| 19 | `scripts/flow-walker.sh`, `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/scratch/README.md` | self-adopted | A, B | `change` | Task 30 |
| 20 | `scripts/autonomous-watcher.sh`, `scripts/commit-on-branch.sh`, `scripts/lib/unit-commit-lib.sh`, `scripts/prompt-injection-screen.sh`, `scripts/remote-run.sh`, `scripts/run-summary.sh`, `scripts/run-test-suite.sh`, and the four graphs of row 16 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 16 and 17 |
| 21 | `harness-runs/clarification_digests/README.md`, `harness-runs/plan_revisions/README.md`, `harness-runs/run_summaries/README.md`, `harness-runs/test_fix_plans/README.md` | self-adopted | A | `no-change` | as row 15 |
| 22 | `scripts/check-command-spelling.sh`, `scripts/lib/sandbox-probe/legs-loopback.sh` | — | A, B | `no-change` | this repository's own checks and probes |
| 23 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 24 |
| 24 | `devscene-run-report/README.md` | — | A | `no-change` | the summary reads the same committed files |
| 25 | `docs/instruction-files.md` | — | A, B | `change` | Task 31 |
| 26 | `docs/cli.md`, `docs/watcher.md`, `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 32 |
| 27 | `docs/config.md`, `docs/analyze.md`, `schemas/devscene.config.schema.json`, `schemas/negative/README.md` | — | A, B | `no-change` | what a key means and how the tests are configured does not change |
| 28 | `docs/development.md` | — | A, B | `no-change` | speaks of the gates and of manifests, not of who runs the tests |
| 29 | `docs/converging-plan-reviews.md`, `docs/outer-loop-verification.md`, `docs/sandbox-record.md`, `docs/sandbox-verification.md`, `docs/github-run-control.md`, `docs/remote-execution.md` | — | A, B | `no-change` | dated records, or text on headless runs and jobs |
| 30 | `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | say that the tests exist and what a person types |
| 31 | `.claude/context/cli.md`, `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/devscene-run-report.md`, `.claude/context/docs-retrieval.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
