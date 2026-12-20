# Story: Start a headless user-review round on the run driver, and update the UI-test plan in every round

## Context

A user-review round is a fix cycle over a person's hands-on review of a finished branch. Today an engine session starts every round itself: it checks that the review file exists, screens the untrusted input, checks the working tree and writes the round's ledger. The run driver starts task runs only.

The round's ledger also has one entry for two things, the UI-test plan update and the QA run. A headless round cannot drive a browser, so it skips that entry whole. Its plan then never covers the fixes, and a later QA run from a terminal does not test them.

This story makes two changes:

- **The ledger entry is split.** A new entry covers the plan update, and the existing one keeps only the QA run. A headless round updates and commits the plan and still skips QA. This holds whether or not `execution.scriptDrivenPlanning` is on, and the engine session always runs the update.
- **The driver starts the round.** With the setting on, the driver checks the review file, writes the round's ledger, runs the prompt-injection screen and checks the working tree, in that order. The engine session then continues at fix planning.

Constraints that bind the whole story:

- A task run starts and runs as it does today. With the setting off, the engine session starts a round as it does today.
- User-review ledgers written before this change get no migration and no fallback.
- Fix planning, the fixes, the plan update, Run gates, the closing steps and the end-of-run checks of a round stay off the driver, and so does the docs catalog run.

**Ship order.** The order leaves the configured layer order in two places. The ledger contract comes before the driver code that copies it. The watcher comes after the plugin and the driver, because it is what turns a driven round on, and it must find both ready. Adopter-facing and developer text follows the code it describes.

**Top risks:** an old ledger or a saved walk could carry into a new round, so that the round is skipped or hands off on the wrong ledger; Tasks 7, 9 and 10 guard this and Task 11 proves it through whole drives. A park during the start could lose an answer the engine session has not read yet, which Task 10 prevents by holding it. The plan update could be skipped again for a headless round, which Tasks 2 and 3 guard by giving each half its own gate.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_setup_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Count the new `RU` entry among a round's ledger phases _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Give the UI-test plan update its own ledger entry, `RU` _(layer: plugin)_ _(points: 10)_
3. [x] **Task 3** — Run the UI-test plan update in every round, and the QA run only where a browser works _(layer: plugin)_ _(points: 20)_
4. [x] **Task 4** — Let the engine session continue a round the run driver started _(layer: plugin)_ _(points: 15)_
5. [x] **Task 5** — Add the graph the run driver walks to start a user-review round _(layer: cli)_ _(points: 10)_
6. [x] **Task 6** — Read a round's records and the working copy's modified files _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Write a round's ledger, and replace an older one _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Add the round's checks to the setup functions _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Register the user-review engine and its questions _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Drive the start of a round, then hand off at fix planning _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove a round's start through whole drives, and document it in the package _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Launch the run driver for user-review rounds _(layer: cli)_ _(points: 20)_
13. [ ] **Task 13** — Update the text an adopter receives about the driver and the plan update _(layer: cli)_ _(points: 8)_
14. [ ] **Task 14** — Describe a driven round in the plugin's flow document _(layer: plugin)_ _(points: 5)_
15. [ ] **Task 15** — Update the setting's documentation, the graph validation and this repository's script copies _(layer: general)_ _(points: 10)_
16. [ ] **Task 16** — Document a driven round and the plan update in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what the driver does in a user-review round, and that a headless round updates the UI-test plan."*

**Derivation entry A — text naming the round's entry ids (command).** `git grep -nwE "R4|RG|R0" -- plugin docs cli/templates README.md ARCHITECTURE.md ROADMAP.md .claude schemas devscene-flow-host/README.md ":!docs/*research*" ":!docs/sandbox-*" ":!docs/development.md"` The excluded files use `R0` to `R4` for sandbox probe rows, or are dated research.

**Derivation entry B — text about the run driver and its setting (command).** `git grep -cE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs cli/templates cli/README.md README.md ARCHITECTURE.md ROADMAP.md CONTRIBUTING.md .claude schemas devscene-flow-host/README.md devscene-run-report/README.md ":!docs/*research*" ":!*.sh" ":!*.json"`

**Derivation entry C — text about the QA phase and the headless skip (command).** `git grep -nE "Phase QA|QA\.0|no-op augment|branch-qa-test|remote-skipped" -- plugin docs cli/templates README.md ARCHITECTURE.md ROADMAP.md .claude devscene-flow-host/README.md ":!docs/*research*" ":!*.sh" ":!*.json"`

**Derivation entry D — text listing the setup graph (command).** `git grep -nF "task_setup" -- cli/README.md cli/templates docs schemas plugin devscene-flow-host/README.md ":!docs/*research*" ":!*.json" ":!*.sh"`

**Derivation entry E — text in JSON and in code comments that describes the setting (command).** `git grep -n "scriptDrivenPlanning" -- schemas/devscene.config.schema.json cli/src/config/model.ts`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every site each entry reaches appears as a row below. A source-code hit is not a corpus site. A row groups a file's hits when one disposition holds for all of them, or names the part that changes.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.3, §1.4, §1.5, §1.7 | — | A, B, C | `change` | Task 2 for the entry, Task 4 for a driven round |
| 2 | `plugin/instructions/user_review_fixes_instructions_core.md` → Phase QA, D.2 and the lines citing them | — | A, C | `change` | Task 3 |
| 3 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Overrides G, K, L and the lines citing them | — | A, C | `change` | Task 3 |
| 4 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | C | `change` | Task 3 for step 7, Task 4 for the start |
| 5 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 4 | — | A | `change` | Task 4 |
| 6 | `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes` | — | B | `change` | Task 4 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row and the interactive-test paragraph | — | A, B, C | `change` | Task 14; its other driver statements describe task-run phases and stay true |
| 8 | `plugin/agents/ui-tests-plan-writer.md` → the augment dispatch | — | C | `no-change` | cites `### QA.0`, which keeps its number and sends the same prompt in every case |
| 9 | `plugin/commands/branch-implement-user-review-semi-autonomous.md` | — | C | `no-change` | its Phase QA still runs both halves, gated on `phases.qa` |
| 10 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | B, C | `no-change` | cites Override L by a heading that does not change; its driver line is about the task engine's reviewers |
| 11 | `plugin/instructions/clarification_digest_instructions.md`, `task_plan_writing_instructions_autonomous.md`, `plan_orchestration_instructions_core.md`, `qa_test_instructions.md`, and `plugin/commands/branch-start-plan.md` | — | B, C | `no-change` | task-run steps, or the QA command itself, unchanged |
| 12 | `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` and the shipped-files table | — | B, C, D | `change` | Task 16 |
| 13 | `docs/remote-execution.md` → the interactive-test phase and script-driven planning sections | — | A, B, C | `change` | Task 16 |
| 14 | `docs/github-run-control.md` → **The progress comment.** | — | A | `change` | Task 16 |
| 15 | `docs/github-run-control.md` → the QA limit, the `completed` row and the silent continuation | — | B, C | `no-change` | QA is still owed from a terminal, and a round never stops on the job's time limit |
| 16 | `docs/instruction-files.md` → the ledger's marks and readers, the screen's citers, the fixes loop | — | A, B, C, D | `change` | Task 16 |
| 17 | `docs/flow-graph-walker.md` → after the end-of-run checks record | — | B, C, D | `change` | Task 16 adds a dated record; the earlier records stay as written |
| 18 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | B | `change` | Task 15 |
| 19 | `docs/config.md` → the `endOfRunChecks` row and **What an `endOfRunChecks` entry's scripts must do.** | — | B | `no-change` | a user-review round still gets no end-of-run checks |
| 20 | `schemas/devscene.config.schema.json` → the setting's description | — | E | `change` | Task 15 |
| 21 | `schemas/README.md` and `docs/development.md` → the lists of validated graphs | — | D | `change` | Task 15 |
| 22 | `docs/development.md` → the headless task-run check naming `/devscene:branch-qa-test` | — | C | `no-change` | describes a task run's ledger |
| 23 | `cli/src/config/model.ts` → the setting's doc comment | — | E | `change` | Task 13 |
| 24 | `cli/README.md` and `cli/templates/scripts/README.md` → the shipped graphs | — | B, D | `change` | Task 13 |
| 25 | `cli/templates/state-dir/flow_progress/README.md`, `improvement_observations/README.md`, `ui_test_plans/README.md` | — | B, C | `change` | Task 13 |
| 26 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `run_analytics/README.md`, `improvement_suggestions.md` | — | B | `no-change` | each describes a step the driver does not take in a round |
| 27 | `devscene-flow-host/README.md` → the engines, setup rows, gate, function tables and command line | — | B, C, D | `change` | Task 11 |
| 28 | `docs/cli.md`, `docs/orchestrator-cost-measurement.md`, `docs/structured-agent-returns.md`, `ARCHITECTURE.md`, `ROADMAP.md` | — | B | `no-change` | write protection, environment checks, dated measurements, launch sites and roadmap rows, none of which depends on the engine |
| 29 | `README.md` → the `/devscene:branch-qa-test` command | — | C | `no-change` | the command is unchanged |
| 30 | `.claude/context/devscene-flow-host.md` | — | B, C | `no-change` | a conventions document is never a plan target, and nothing it states is falsified |
