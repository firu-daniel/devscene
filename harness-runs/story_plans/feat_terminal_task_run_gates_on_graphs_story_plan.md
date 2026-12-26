# Story: A task run typed in a terminal takes its gates from the headless run's graph

## Context

`/devscene:branch-start-plan-autonomous` hands planning, implementation and the reviews to the flow host. For the gates its session still follows long instructions: it starts each round and waits, builds the prompts of the test fix plan's writer and reviewer, runs the fixes, commits and ticks. A headless run does the same from one graph and the flow host's code. This story moves the typed run's gates onto that graph, up to the ledger entry `G`.

**How it works.** The mechanism is the one that already drives a typed run's reviews. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, prints one action and exits.

**What is new.**

- The interactive tests stand between the reviews and the gates, and they stay the session's. The flow host hands the run over at the ledger entry `E` when it is open. The session tests, ticks `E` and types nothing: it issues the first command again. With `E` skipped, the same call goes from the last review to the gates.
- A gate round can outlast a command of the session. A call therefore ends while the round runs on, with a new action, `wait`, and the next call collects the result.
- The gates of a typed run start without a sandbox, so without the launcher a headless run asks.
- The user works in the same checkout, so the user's files stay out of the commits and out of what an interrupted step loses.

**One change to headless runs.** Killed between the tick of a test fix and its commit, then continued headless, a run takes the fix for done. Both routes now take that tick back.

**What binds every task.**

- Apart from that gap, headless runs, docs catalog runs, user-review rounds, and a task run's start, planning, implementation and reviews behave as before.
- No graph file changes.
- Prompts, ticks, ledger entries and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed run.
- The supervised and semi-autonomous flows and the user-review fix flow keep every instruction they read, those for their gates included.
- There is no fallback to the old way and no setting for it.

**Ship order.** The flow host ships first, although `cli` is the first configured layer, because the shipped texts and the plugin describe the finished command. The catch-all layer is last.

**Top risks:** A finished round could be run again after every answer while the user has uncommitted files, because the gate script reuses a verdict only over a clean tree; Task 2 keeps the verdict and Task 12 proves it. STOP typed between two calls could leave the round running, which Tasks 3 and 7 prevent. A change of the user's could be swept into a test fix's commit or lost with an interrupted one, which Task 5 prevents and Task 13 proves in both kinds of checkout.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_run_gates_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Let a gate round outlast the call that started it _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Keep a round's verdict while the user has uncommitted files _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Let a typed call end with no agent out _(layer: devscene-flow-host)_ _(points: 10)_
4. [x] **Task 4** — Tell the user's files from a gate round's _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Guard the user's files at every step of the gates _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Pass the gates' memory between two calls _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Run the Run gates row in a typed run _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Take back a test fix's tick that no commit holds, on both routes _(layer: devscene-flow-host)_ _(points: 10)_
9. [x] **Task 9** — Drive the gates from the command, after the interactive tests _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Carry the planted task run on to the gates _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Hold typed gates equal to headless ones _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove interruptions, stops and changes of route in the gates _(layer: devscene-flow-host)_ _(points: 20)_
13. [x] **Task 13** — Prove the user's changes survive the gates _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Document the typed gates in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
15. [x] **Task 15** — Bring the shipped script texts and one check in line _(layer: cli)_ _(points: 10)_
16. [x] **Task 16** — Give the session the wait and the second start _(layer: plugin)_ _(points: 10)_
17. [ ] **Task 17** — Take the gates out of the orchestration instructions _(layer: plugin)_ _(points: 20)_
18. [ ] **Task 18** — Say in the plugin's flow documents who runs a typed run's gates _(layer: plugin)_ _(points: 10)_
19. [ ] **Task 19** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
20. [ ] **Task 20** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
21. [ ] **Task 21** — Document how a typed run takes its gates _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the documentation phase and the closing steps, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves, the gates of those other flows included."* and *"The documentation says how the gates of a task run typed in a terminal run, and which parts of the run still follow the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or the gates' graph (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|branch-start-plan-autonomous|task_run_gates" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the gates phase, its two scripts or the two instruction files (command).** Re-run verbatim:

```
git grep -lE "Phase G|G\.[0-5] |run-test-suite\.sh|launch-sandboxed-gates|plan_orchestration_instructions_autonomous|task_plan_writing_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a step of its gates.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry C reaches none. The research folders under `docs/` are left out of A and B because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-plan-autonomous.md` | — | B | `change` | Task 16 |
| 2 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 16 |
| 3 | `plugin/instructions/terminal_walk.md` | — | no entry; the typed walk's module, which A's pattern names | `change` | Task 16, the new action |
| 4 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 17 |
| 5 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A, B | `change` | Task 17 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md` | — | A, B | `change` | Task 18 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A | `change` | Task 18 |
| 8 | `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/unit_loop_core.md`, `plugin/instructions/mode_contract.md` | — | B | `no-change` | the semi-autonomous flow and the user-review flow run Phase G and row `G.4`, and the graphs cut the prompts from the core |
| 9 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A | `no-change` | the docs catalog flow |
| 10 | `plugin/instructions/user_review_fixes_instructions.md`, `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_core.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, `plugin/commands/branch-implement-user-review-semi-autonomous.md` | — | B | `no-change` | the user-review flow, its gates included |
| 11 | `plugin/instructions/code_review_instructions.md`, `plugin/instructions/code_review_fixes_instructions.md` | — | B | `no-change` | the supervised flow |
| 12 | `plugin/agents/architecture-reviewer.md`, `plugin/agents/layer-implementer.md`, `plugin/agents/test-fix-plan-writer.md`, `plugin/schemas/layer-implementer.return.json` | — | B | `no-change` | the agents' work and returns are the same on both routes |
| 13 | `plugin/commands/branch-answer.md`, `plugin/instructions/clarification_digest_instructions.md` | — | B | `no-change` | cite the clarification channel, whose heading and format stay |
| 14 | `cli/templates/scripts/flow-walker.sh` (header) | template | A | `change` | Task 15 |
| 15 | `cli/templates/scripts/run-test-suite.sh` (header) | template | B | `change` | Task 15 |
| 16 | `cli/templates/scripts/README.md` | — | A, B | `change` | Task 15 |
| 17 | `cli/templates/state-dir/flow_progress/README.md` | template | A | `change` | Task 15 |
| 18 | `cli/templates/scripts/launch-sandboxed-gates.sh` | template | B | `no-change` | its header names the run driver as its only caller, which stays true: a typed run does not ask it |
| 19 | `cli/templates/scripts/flows/task_run_gates.graph.json`, `task_setup.graph.json`, `task_plan_writing.graph.json`, `user_review_run_gates.graph.json`, `docs_catalog_setup.graph.json`, `docs_catalog_documents.graph.json` | template | A, B | `no-change` | any change would change every run's graph digest |
| 20 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/run-analytics.sh`, `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/lib/run-analytics.jq`, `cli/templates/scripts/lib/run-analytics-report.jq` | template | A, B | `no-change` | headless runs, or facts about the gate files that do not change |
| 21 | `cli/templates/claude/settings.autonomous.json`, `cli/README.md` | — | A, B | `no-change` | the scripts they name are still run by the sessions of typed flows |
| 22 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md`, `test_run_logs/README.md` | template | A, B | `no-change` | they describe the closing phase, the docs flow, a user-review round, or the gate files whoever starts the round |
| 23 | `scripts/flow-walker.sh`, `scripts/run-test-suite.sh` | self-adopted | A, B | `change` | Task 19 |
| 24 | `harness-runs/flow_progress/README.md` | self-adopted | A | `change` | Task 19 |
| 25 | `scripts/launch-sandboxed-gates.sh`, `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/run-analytics.sh`, `scripts/lib/harness-run-lib.sh`, `scripts/lib/run-analytics.jq`, `scripts/lib/run-analytics-report.jq` and the six graphs of row 19 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 18 to 20 |
| 26 | `harness-runs/clarification_digests/README.md`, `improvement_observations/README.md`, `run_summaries/README.md`, `test_fix_plans/README.md`, `test_run_logs/README.md` | self-adopted | A, B | `no-change` | as row 22 |
| 27 | `scripts/check-command-spelling.sh`, `scripts/gate-worker-start-probe.sh`, `scripts/python-service.sh`, `scripts/run-gates.sh`, `scripts/lib/gate-round-lib.sh`, `scripts/lib/sandbox-probe/core.sh`, `legs-detached.sh`, `legs-gate-sandbox.sh`, `legs-local.sh`, `session.sh` | — | A, B | `no-change` | this repository's own checks and probes, which start the gate scripts themselves |
| 28 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 14 |
| 29 | `docs/instruction-files.md` | — | A, B | `change` | Task 20 |
| 30 | `docs/cli.md` | — | A, B | `change` | Task 21 |
| 31 | `docs/watcher.md` | — | A, B | `change` | Task 21 |
| 32 | `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 21 |
| 33 | `docs/config.md`, `schemas/devscene.config.schema.json` | — | A, B | `no-change` | still true: a typed task run gets no end-of-run checks, runs the interactive tests, and runs both commands once per round |
| 34 | `docs/converging-plan-reviews.md`, `docs/development.md`, `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/sandbox-record.md`, `docs/second-runtime-port-decision.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records, or text on headless runs or another subject |
| 35 | `docs/remote-execution.md`, `docs/github-run-control.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of jobs, or of what a person types, not of who takes the steps |
| 36 | `.claude/context/conventions.md`, `.claude/context/devscene-flow-host.md`, `.claude/context/plugin.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
