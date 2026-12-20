# Story: Update the UI-test plan for a user-review round's fixes on the run driver

## Context

A user-review round is a fix cycle over a person's hands-on review of a finished branch. With `execution.scriptDrivenPlanning` on, the run driver already starts a headless round, plans its fixes, implements them and commits them. An engine session then does everything else, the UI-test plan update included.

This story moves that update to the driver. After the round's last fix, the driver has `ui-tests-plan-writer` update the plan, commits and pushes the result, and ticks the ledger entry `RU`. The engine session starts at the round's next open step.

The update becomes one new graph and one new row of the driver's table for user-review rounds. The row owns `RU`.

Constraints that bind the whole story:

- A changed plan and the `RU` tick land in one commit. With nothing to add, or no UI, `RU` is ticked by its own `chore: Flow progress RU for <branch>` commit. The Done summary tells the cases apart from the history, so an unchanged plan never gets a `chore: Add UI-test plan` commit.
- An unfinished update is done again from the committed plan. A half-written one reaches no commit.
- A finished update is never repeated.
- With `phases.qa` off, `RU` is already `[-]` and no writer starts.
- A task run behaves as it does today, and so does a round with the setting off.
- A round already in progress when this lands gets no migration and no fallback. It may park once on the graph-change question.

**Ship order.** The order leaves the configured layer order in two places. The graph comes first, because the driver walks it. The plugin's hand-off text and the watcher come after the driver, because they tell the engine session to skip work the driver must already do.

**Top risks:** a commit resumed in a new GitHub job could land a mix of two plan versions, or tick `RU` over a lost update, because the state bundle keeps tracked files and adds new ones; Task 3 records what the writer left and Task 5 commits only that. The driver could run into the job's time limit, because a row's first agent is exempt from the time check; Tasks 7 and 9 lift that exemption once the drive has done other work. A killed commit could leave `RU` ticked on disk alone, and the next launch would commit that tick without the plan; Task 3 prevents it and Task 11 proves it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_ui_test_plan_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Add the graph the run driver walks to update the UI-test plan _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Name the update's ledger entry and read the parks of one round _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Record an unfinished update and undo an uncommitted tick _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Prompt the writer and check what it left _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Commit the update, the questions' changes and the tick _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Act on a stopped update: parks, pauses and stops _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Run one drive of the update _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Hold the update's graph to the documents it duplicates _(layer: devscene-flow-host)_ _(points: 10)_
9. [x] **Task 9** — Give the user-review engine its UI-test plan row _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Prove the update through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Prove that an interrupted update is done again _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Document the update in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Let the engine session start after the UI-test plan update _(layer: plugin)_ _(points: 10)_
14. [ ] **Task 14** — Launch a round's engine session with the update done _(layer: cli)_ _(points: 15)_
15. [ ] **Task 15** — Update the text an adopter receives about a driven round _(layer: cli)_ _(points: 10)_
16. [ ] **Task 16** — Update the setting's documentation, the graph validation and this repository's script copies _(layer: general)_ _(points: 10)_
17. [ ] **Task 17** — Document the driven update in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says that the driver updates a round's UI-test plan, and where the engine session takes over."*

**Derivation entry A — text about the driven fixes, their graph and the hand-off (command).** `git grep -lE "user_review_fixes\.graph|THE RUN DRIVER STARTED|after the fixes|after its fixes|implements? (the|a|those|that) .*fixes|steps after the fixes" -- plugin docs schemas cli/README.md cli/src cli/templates package.json README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry B — other text about the run driver and its setting (command).** `git grep -lE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry C — text about the UI-test plan update and its writer (command).** `git grep -lE "QA\.0|\bRU\b|UI-test plan (update|augment)|ui-tests-plan-writer" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every file each entry reaches appears in a row below. A file this branch edits that no entry reaches needs no row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started** | — | A, B | `change` | Task 13 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4 and §1.5 | — | B, C | `change` | Task 13 |
| 3 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** | — | B, C | `change` | Task 13; Override L's rule for the Done summary stays true |
| 4 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row | — | A, B, C | `change` | Task 13 |
| 5 | `plugin/instructions/user_review_fixes_instructions_core.md`, `user_review_fixes_instructions_semi_autonomous.md` | — | C | `no-change` | QA.0 as a session runs it; the driver cuts its prompt from QA.0's block unchanged |
| 6 | `plugin/agents/ui-tests-plan-writer.md`, `ui-tests-plan-reviewer.md`, `README.txt`, `plugin/schemas/ui-tests-plan-writer.return.json` | — | C | `no-change` | the writer gets the same prompt and returns the same object |
| 7 | `plugin/agents/user-review-fix-plan-writer.md` | — | A | `no-change` | how a fix plan is written |
| 8 | `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `task_plan_writing_instructions_autonomous.md`, `task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_semi_autonomous.md` | — | B, C | `no-change` | task-run steps, and rules on who reads an answer that stay true |
| 9 | `plugin/instructions/clarification_digest_instructions.md`, `improvement_observations_instructions.md` | — | B | `no-change` | statements true of every driver row |
| 10 | `plugin/instructions/qa_test_instructions.md`, `untrusted_input.md`, `plugin/commands/branch-qa-test.md`, `branch-start-docs-autonomous.md`, `branch-start-plan.md`, `branch-start-plan-semi-autonomous.md`, `plugin/samples/sample_task_plan.md` | — | C | `no-change` | other flows that dispatch or name the writer |
| 11 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 12 |
| 12 | `cli/README.md`, `cli/templates/scripts/README.md` → the shipped graphs | — | A, B | `change` | Task 15 |
| 13 | `cli/src/config/model.ts` → the setting's doc comment and its reader's | — | A, B, C | `change` | Task 15 |
| 14 | `cli/templates/state-dir/flow_progress/README.md` | — | A, B, C | `change` | Task 15 |
| 15 | `cli/templates/state-dir/ui_test_plans/README.md` | — | C | `change` | Task 15 |
| 16 | `cli/src/generators/outerLoopScripts.ts` → the graph rows | — | A, B | `change` | Task 1 |
| 17 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | — | A, B | `no-change` | the fixes' review files |
| 18 | `cli/src/config/check.ts`, `cli/src/doctor/checks.ts`, `cli/src/generators/writeProtection.ts` | — | B | `no-change` | key checks, environment checks and the protected `flows/` folder do not name what a round drives |
| 19 | `cli/templates/scripts/lib/run-analytics-report.jq`, `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `improvement_suggestions.md`, `plan_revisions/README.md`, `run_analytics/README.md` | — | B | `no-change` | steps the update does not touch, or statements true of every driver row |
| 20 | `schemas/devscene.config.schema.json` → the setting's description, `schemas/README.md` → the validated graphs | — | A, B, C | `change` | Task 16 |
| 21 | `package.json` → `validate:graphscene-schema` | — | A | `change` | Task 16 |
| 22 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | B, C | `change` | Task 16 |
| 23 | `docs/development.md` → Gate 3's list of graphs | — | A | `change` | Task 16 |
| 24 | `docs/watcher.md` → the shipped files and the script-driven planning section | — | A, B | `change` | Task 17 |
| 25 | `docs/remote-execution.md` → the script-driven planning section and the walker state | — | B, C | `change` | Task 17 |
| 26 | `docs/flow-graph-walker.md` → `### A user-review round's fixes` | — | A, B, C | `change` | Task 17 adds a dated record after it; the record stays as written |
| 27 | `docs/instruction-files.md` → `### The fixes loop` | — | A, B, C | `change` | Task 17 |
| 28 | `docs/cli.md`, `docs/converging-plan-reviews.md`, `docs/github-run-control.md`, `docs/structured-agent-returns.md`, `docs/orchestrator-cost-measurement.md` | — | B, C | `no-change` | write protection, plan reviews, the progress comment's phases, return blocks and dated measurements |
| 29 | `docs/retrieval-eval-results.md`, `docs/second-runtime-port-decision.md` | — | C | `no-change` | dated records that quote file names |
| 30 | `ARCHITECTURE.md`, `ROADMAP.md` | — | B, C | `no-change` | launch sites and agent tool lists that do not change, and a whole-flow item that stays open because later round steps are still the engine session's |
