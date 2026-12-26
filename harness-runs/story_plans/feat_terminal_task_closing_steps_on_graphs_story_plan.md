# Story: A task run typed in a terminal takes its closing steps from the headless run's graphs

## Context

`/devscene:branch-start-plan-autonomous` hands a run to the flow host until its documentation phase is over. After that its session still follows long instructions for the branch statistics, the improvement observations, the clarification digest, the completion check and the run summary, and it gets no end-of-run checks. A headless run does the same work from four graphs and the flow host's code. This story moves the typed run's closing steps onto those graphs and applies the end-of-run checks after them.

**How it works.** The mechanism is the one that already drives the run's documentation phase. Each call of the main checkout's `flow-walker.sh` runs the flow host until it needs an agent or an answer, prints one action and exits. The call that ends the documentation phase goes straight on to the statistics, whose writer is the only agent of the closing steps. After the last step the call applies the checks, as a docs catalog run already does.

**What is new.**

- The flow host records the improvement observations of a typed run. One typed `run` with its `returned` calls counts as one headless launch. Until their own step they are held outside the branch, in the record a headless run of the branch uses, so either route finds what the other left.
- The session writes down what went wrong in the interactive tests in one ignored file, and the flow host takes it over.
- The user works in the same checkout. Where a headless step would overwrite or commit a change of the user's in a closing file, a typed run asks first.

**What binds every task.**

- A headless run that no session took part in behaves as before, and so do docs catalog runs, user-review rounds and a typed task run up to the end of its documentation phase.
- No graph file changes, because that would change the digest every running task run has recorded.
- Prompts, files, ticks and commits come from the same functions on both routes.
- The flow host starts no agent session in a typed run.
- The user-review fix flow keeps every instruction it reads.
- There is no fallback to the old way and no setting for it.

**Ship order.** The flow host ships first, although `cli` is the first configured layer, because the shipped texts and the plugin describe the finished command. The catch-all layer is last.

**Top risks:** Observations could be lost or doubled across calls, stops and takeovers, which Task 1 prevents and Tasks 12 and 13 prove. A change of the user's in a closing file could be overwritten or committed, or the run's own leftovers taken for the user's, which Tasks 4 to 6 prevent and Task 14 proves in both kinds of checkout. The two routes could come apart unnoticed, so Task 11 compares their prompts, files and commits.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_terminal_task_closing_steps_on_graphs/task_<K>_plan.md`.

1. [x] **Task 1** — Hold a typed run's observations between two calls _(layer: devscene-flow-host)_ _(points: 20)_
2. [x] **Task 2** — Record what a typed run's agents did _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Take over the session's notes of the interactive tests _(layer: devscene-flow-host)_ _(points: 10)_
4. [x] **Task 4** — Tell the user's changes in the closing files from the run's _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Guard the closing steps that start no agent _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Run the statistics row in a typed run _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Leave the run's own leftovers out of the end-of-run question _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Drive a typed task run to its end from the command _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — Carry the planted task run on to its end _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — End the older typed suites where they ended before _(layer: devscene-flow-host)_ _(points: 10)_
11. [x] **Task 11** — Hold typed closing steps equal to headless ones _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Hold the observations of both routes against each other _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Prove interruptions, stops and changes of route in the closing steps _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Prove the user's changes survive the closing steps _(layer: devscene-flow-host)_ _(points: 20)_
15. [x] **Task 15** — Document the typed closing steps in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [x] **Task 16** — Take the task run's summary heading from the flow host's records _(layer: devscene-run-report)_ _(points: 5)_
17. [x] **Task 17** — Let the park-answer check admit a fork that reads no pair _(layer: cli)_ _(points: 5)_
18. [x] **Task 18** — Bring the shipped texts in line _(layer: cli)_ _(points: 15)_
19. [ ] **Task 19** — Give the session the run's end instead of its closing steps _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Cut the orchestration fork down to the interactive tests _(layer: plugin)_ _(points: 20)_
21. [ ] **Task 21** — Take the task run's closing steps out of the shared modules _(layer: plugin)_ _(points: 15)_
22. [ ] **Task 22** — Say in the plugin's flow documents who closes a typed run _(layer: plugin)_ _(points: 10)_
23. [ ] **Task 23** — Update this repository's own copies of the shipped files _(layer: general)_ _(points: 5)_
24. [ ] **Task 24** — Update the maintainer notes on the instruction files _(layer: general)_ _(points: 10)_
25. [ ] **Task 25** — Document how a typed task run ends _(layer: general)_ _(points: 20)_
26. [ ] **Task 26** — Record the decisions and update the watcher reference _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes and the user-review fix flow still find everything they do themselves, that flow's own closing steps included, and so do the supervised and semi-autonomous flows."* and *"The documentation says how the closing steps and the end-of-run checks of a task run typed in a terminal run, and that the interactive tests are the one part that still follows the session's instructions."*

**Derivation entry A — files that speak of a flow typed in a terminal, its command or a closing graph (command).** Re-run verbatim:

```
git grep -lE "terminal_walk\.md|(typed|started) (in|from) a terminal|branch-start-plan-autonomous|task_(branch_statistics|improvement_observations|clarification_digest|run_complete)" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry B — files that name the closing steps, their overrides and modules, or the end-of-run checks (command).** Re-run verbatim:

```
git grep -lE "closing step|Override [DIJL][^A-Za-z]|endOfRunChecks|improvement_observations_instructions|clarification_digest_instructions|plan_orchestration_instructions_autonomous" -- plugin docs cli/templates cli/README.md scripts schemas .claude/context harness-runs/lessons.md "harness-runs/*/README.md" README.md ARCHITECTURE.md llms.txt devscene-flow-host/README.md devscene-run-report/README.md ":(exclude,glob)docs/*-research/**"
```

**Derivation entry C — files that say who runs the summary script (command).** Re-run verbatim:

```
git grep -lE "run-summary\.sh" -- cli/templates/scripts/run-summary.sh scripts/run-summary.sh cli/templates/state-dir "harness-runs/*/README.md" devscene-run-report/README.md
```

**Derivation entry D — standing-artifact rows (procedure).** Artifact: `harness-runs/lessons.md`. Traversal: its `## ` headings in file order, then each one-line rule under them. Decision rule: a rule is a site when it gives the session of a typed task run a closing step.

**Closure invariant:** every site any derivation entry reaches appears as a row below. Entry D reaches none. The research folders under `docs/` are left out because they record what was true when they were written.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-plan-autonomous.md` | — | B | `change` | Task 19 |
| 2 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` | — | A, B | `change` | Task 19 |
| 3 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | A, B | `change` | Task 20 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` | — | A, B | `change` | Task 21 |
| 5 | `plugin/instructions/improvement_observations_instructions.md`, `plugin/instructions/clarification_digest_instructions.md` | — | B | `change` | Task 21 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md`, `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` | — | A, B | `change` | Task 22 |
| 7 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | A | `no-change` | the docs catalog flow |
| 8 | `plugin/instructions/user_review_fixes_instructions_autonomous.md`, `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | B | `no-change` | the user-review fix flow, whose session keeps its closing steps |
| 9 | `plugin/commands/branch-answer.md`, `plugin/commands/branch-status.md`, `plugin/scripts/README.md` | — | B | `no-change` | cite the digest's policy, a headless docs run's state or a helper, not who closes a typed task run |
| 10 | `cli/templates/scripts/flow-walker.sh` (header), `cli/templates/scripts/run-summary.sh` (header) | template | A, C | `change` | Task 18 |
| 11 | `cli/templates/scripts/README.md` | — | A | `change` | Task 18 |
| 12 | `cli/templates/state-dir/flow_progress/README.md`, `improvement_observations/README.md`, `clarification_digests/README.md`, `run_summaries/README.md` | template | A, B, C | `change` | Task 18 |
| 13 | `cli/templates/state-dir/docs_catalog/README.md`, `test_fix_plans/README.md`, `ui_test_plans/README.md`, `improvement_suggestions.md` | template | A, B | `no-change` | the documentation phase, the gates, the interactive tests or triage |
| 14 | `cli/templates/scripts/flows/task_branch_statistics.graph.json`, `task_improvement_observations.graph.json`, `task_clarification_digest.graph.json`, `task_run_complete.graph.json` | template | A | `no-change` | any change would change the digest of every running task run; the closing sentence on their only reader goes stale, which Task 26 records |
| 15 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json`, `docs_catalog_setup.graph.json`, `task_plan_writing.graph.json`, `task_setup.graph.json` | template | A | `no-change` | other parts of a run |
| 16 | `cli/templates/scripts/autonomous-watcher.sh`, `cli/templates/scripts/prompt-injection-screen.sh`, `cli/templates/scripts/lib/harness-run-lib.sh` | template | A, B | `no-change` | headless runs, or the screen |
| 17 | `cli/templates/claude/settings.autonomous.json` | — | A | `no-change` | the unattended profile |
| 18 | `scripts/flow-walker.sh`, `scripts/run-summary.sh` | self-adopted | A, C | `change` | Task 23 |
| 19 | `harness-runs/flow_progress/README.md`, `harness-runs/improvement_observations/README.md`, `harness-runs/clarification_digests/README.md`, `harness-runs/run_summaries/README.md` | self-adopted | A, B, C | `change` | Task 23 |
| 20 | `harness-runs/test_fix_plans/README.md`, `scripts/autonomous-watcher.sh`, `scripts/prompt-injection-screen.sh`, `scripts/lib/harness-run-lib.sh`, and the eight graphs of rows 14 and 15 under `scripts/flows/` | self-adopted | A, B | `no-change` | as rows 13 to 16 |
| 21 | `scripts/check-command-spelling.sh` | — | A | `no-change` | this repository's own check |
| 22 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 15 |
| 23 | `devscene-run-report/README.md` | — | C | `no-change` | describes the command, not which route calls it |
| 24 | `docs/instruction-files.md` | — | A, B | `change` | Task 24 |
| 25 | `docs/cli.md`, `docs/config.md` | — | A, B | `change` | Task 25 |
| 26 | `docs/watcher.md`, `docs/flow-graph-walker.md` (a new dated section; older entries keep their text) | — | A, B | `change` | Task 26 |
| 27 | `schemas/devscene.config.schema.json`, `schemas/negative/README.md`, `schemas/negative/end-of-run-check-script-outside-repository.json`, `schemas/negative/end-of-run-check-without-fix.json` | — | A, B | `no-change` | what the key means and accepts stays true |
| 28 | `docs/development.md`, `docs/remote-execution.md`, `README.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of gates, jobs or what a person types |
| 29 | `docs/converging-plan-reviews.md`, `docs/outer-loop-verification.md`, `docs/sandbox-verification.md`, `docs/typecheck-key-decision.md` | — | A, B | `no-change` | dated records |
| 30 | `.claude/context/conventions.md`, `.claude/context/plugin.md`, `.claude/context/devscene-flow-host.md` | — | A, B | `no-change` | conventions documents; the falsified sentences go to `corpus_staleness` |
