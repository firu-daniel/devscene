# Story: Implement, review and commit a user-review round's fixes on the run driver

## Context

A user-review round is a fix cycle over a person's hands-on review of a finished branch. With `execution.scriptDrivenPlanning` on, the run driver already starts a headless round and has its fix plan written, reviewed and committed. An engine session then does everything else, the fixes included.

This story moves the fixes to the driver. For each open fix of the round's plan, in plan order, the driver has every layer implemented and reviewed, then commits the fix. The engine session starts at the round's next open step.

The driver already has a loop that implements a list of units, used by task runs. The fixes become one new graph and one new row over that loop, owning the ledger entry `R3`. The loop gains what a task run does not use: a review of each layer, a review limit that survives a stop, a commit type chosen by severity, and answers matched to one fix of one round.

Constraints that bind the whole story:

- A resume never resets a review limit. Only a person's answer to the limit question does.
- The driver parks on every blocker the implementer returns.
- Each fix lands in one commit with its tick and its review files. An unfinished fix reaches no commit.
- `R3` is ticked by its own `chore: Flow progress R3 for <branch>` commit, also for a plan with no fixes. The engine session's Done summary reads the history back to that commit.
- A task run behaves as it does today, and so does a round with the setting off.
- A round already in progress when this lands gets no migration and no fallback. It may park once on the graph-change question.

**Ship order.** The order leaves the configured layer order in two places. Two plugin definitions and the graph come first, because the driver's agents and its walk use them. The plugin's hand-off text and the watcher come after the driver, because they tell the engine session to skip work the driver must already do.

**Top risks:** a stop could lose the count of failed reviews, because the loop counts in memory and a GitHub job starts from a fresh checkout; Task 7 counts from the review files and Task 18 carries those files between jobs. A killed driver's leftover edits could park the next launch or reach a commit, which Task 10 prevents and Task 16 proves. An answer could reach the wrong fix or the wrong round, which Task 9 prevents by naming both in every park.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_fix_loop_driver/task_<K>_plan.md`.

1. [x] **Task 1** — State a Should Fix's commit type in the user-review fix plan _(layer: plugin)_ _(points: 8)_
2. [x] **Task 2** — Have the layer reviewer judge the implementer's recorded assumptions _(layer: plugin)_ _(points: 8)_
3. [x] **Task 3** — Hold the assumption line aligned with the layer reviewer _(layer: cli)_ _(points: 5)_
4. [x] **Task 4** — Add the graph the run driver walks to implement a round's fixes _(layer: cli)_ _(points: 15)_
5. [x] **Task 5** — Give the per-entry loop a review limit step _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Commit a user-review fix under its severity's commit type _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Count a fix's failed reviews from its review files _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Send each layer's failed review back to its implementer _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Declare the fix row and match answers to one fix of one round _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Find and undo what an interrupted fix left behind _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Run one drive of a round's fixes _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Ask about a spent review limit by fix, layer and review file _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Hold the fix graph to the documents it duplicates _(layer: devscene-flow-host)_ _(points: 10)_
14. [x] **Task 14** — Give the user-review engine its fix row _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Prove a round's fixes through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Prove that interrupted fixes continue from their commits _(layer: devscene-flow-host)_ _(points: 20)_
17. [ ] **Task 17** — Document the driven fixes in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
18. [ ] **Task 18** — Carry an unfinished fix's review files between GitHub jobs _(layer: cli)_ _(points: 15)_
19. [ ] **Task 19** — Let the engine session start after the fixes _(layer: plugin)_ _(points: 15)_
20. [ ] **Task 20** — Launch a round's engine session at its next open step _(layer: cli)_ _(points: 10)_
21. [ ] **Task 21** — Update the text an adopter receives about a driven round _(layer: cli)_ _(points: 10)_
22. [ ] **Task 22** — Update the setting's documentation, the graph validation and this repository's script copies _(layer: general)_ _(points: 15)_
23. [ ] **Task 23** — Document the driven fixes in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says that the driver implements a round's fixes, and where the engine session takes over."*

**Derivation entry A — text about a round's fix planning, its graph and the hand-off (command).** `git grep -lE "user_review_fix_planning|implementing the (fixes|findings)|[Ff]ix planning|THE RUN DRIVER STARTED" -- plugin docs schemas cli/README.md cli/src cli/templates package.json README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry B — other text about the run driver and its setting (command).** `git grep -lE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry C — text about a fix's review files, recorded assumptions and the files a job carries (command).** `git grep -lE "user_review_fix_plan_point_reviews|[*][*]Assumption:[*][*]|ui_test_plan_reviews/<branch>/" -- plugin docs cli/templates ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every file each entry reaches appears in a row below. A file this branch edits that no entry reaches needs no row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started** | — | A, B | `change` | Task 19 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4 and §1.5 | — | A, B | `change` | Task 19 |
| 3 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a) | — | A | `change` | Task 19 adds the fix graph's parks to the origins it never appends |
| 4 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row and the ask-vs-assume paragraph | — | A, B, C | `change` | Task 19 |
| 5 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → the clause saying who judges a recorded assumption | — | B, C | `change` | Task 2 deletes the clause |
| 6 | `plugin/agents/layer-implementer.md`, `branch-reviewer.md`, `skeptic-reviewer.md` | — | C | `no-change` | how an assumption is written, and the branch-level reading of a task run's, stay true |
| 7 | `plugin/instructions/user_review_fixes_instructions_core.md` → the findings root | — | C | `no-change` | the driver writes the same folder |
| 8 | `plugin/instructions/clarification_digest_instructions.md`, `improvement_observations_instructions.md`, `plan_orchestration_instructions_autonomous.md` | — | B | `no-change` | task-run steps, or statements true of every driver row |
| 9 | `plugin/agents/ui-tests-plan-reviewer.md`, `plugin/instructions/task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_semi_autonomous.md`, `plugin/samples/sample_task_plan.md` | — | C | `no-change` | UI-test plan reviews and the sample's list of folders |
| 10 | `devscene-flow-host/README.md` | — | A, B | `change` | Task 17 |
| 11 | `cli/README.md`, `cli/templates/scripts/README.md` → the shipped graphs | — | A, B | `change` | Task 21 |
| 12 | `cli/templates/state-dir/flow_progress/README.md` → who writes a round's entries | — | A, B | `change` | Task 21 |
| 13 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | — | C | `change` | Task 21 |
| 14 | `cli/src/config/model.ts` → the setting's doc comment and its reader's | — | A, B | `change` | Task 21 |
| 15 | `cli/src/generators/outerLoopScripts.ts` → the graph rows | — | A, B | `change` | Task 4 |
| 16 | `cli/src/config/check.ts`, `cli/src/doctor/checks.ts`, `cli/src/generators/writeProtection.ts` | — | B | `no-change` | key checks, environment checks and the protected `flows/` folder do not name what a round drives |
| 17 | `cli/templates/scripts/lib/run-analytics-report.jq`, `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `improvement_suggestions.md`, `plan_revisions/README.md`, `run_analytics/README.md` | — | B | `no-change` | steps the fixes do not touch, or statements true of every driver row |
| 18 | `schemas/devscene.config.schema.json` → the setting's description, `schemas/README.md` → the validated graphs | — | A, B | `change` | Task 22 |
| 19 | `package.json` → `validate:graphscene-schema` | — | A | `change` | Task 22 |
| 20 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | A, B | `change` | Task 22 |
| 21 | `docs/development.md` → Gate 3's list of graphs | — | A | `change` | Task 22 |
| 22 | `docs/watcher.md` → the shipped files and the script-driven planning section | — | A, B | `change` | Task 23 |
| 23 | `docs/remote-execution.md` → the script-driven planning section and the state bundle | — | A, B, C | `change` | Task 23 |
| 24 | `docs/flow-graph-walker.md` → `### A user-review round's fix planning` | — | A, B, C | `change` | Task 23 adds a dated record after it; the record stays as written |
| 25 | `docs/instruction-files.md` → the steps and citers of a driven round | — | A, B | `change` | Task 23 |
| 26 | `docs/converging-plan-reviews.md` | — | A, B | `no-change` | the fix-plan loop, which does not change |
| 27 | `docs/cli.md`, `docs/github-run-control.md`, `docs/structured-agent-returns.md`, `docs/orchestrator-cost-measurement.md` | — | B | `no-change` | write protection, environment checks, a silent time stop, return blocks and dated measurements |
| 28 | `ARCHITECTURE.md`, `ROADMAP.md` | — | B | `no-change` | launch sites that do not change, and a whole-flow item that stays open because later round steps are still the engine session's |
