# Story: Run a user-review round's gates on the run driver, up to its test fixes

## Context

A user-review round is a fix cycle over a person's hands-on review. With `execution.scriptDrivenPlanning` on, the run driver already starts a headless round, plans and implements its fixes and updates its UI-test plan, then hands off at `RG`. An engine session runs the whole Run gates phase.

This story moves the round's Run gates to the driver as far as the test fixes. The driver runs the gate rounds and acts on each verdict. On a pass it ticks `RG`. On a fail it writes the round's test fix plan, has it checked by the architecture gate, and commits it. When that plan has open findings, the driver hands off at `RG`, and the engine session makes and reviews the fixes and continues the round from there. It also hands off at `RG` when the gate launcher answers `in-session`. A plan with nothing fixable, and a fail at the round cap, park the round.

The work is one new graph and one new row, after the UI-test plan row, in the driver's table for user-review rounds. The row reuses the task run's Run gates functions, prompts and parks, keyed by the round's gate key `review_<n>` and its ledger entry `RG`.

Constraints that bind the whole story:

- A task run's Run gates keep their files, parks and commits. Every new parameter defaults to the task run's value.
- With the setting off, the engine session runs a round's Run gates as it does today.
- A round's gate runs, test fix plans, reviews, parks and walk are its own. A task run's on the same branch and an earlier round's are neither read nor changed.
- A round already in progress when this lands gets no migration and no fallback (decided 2026-12-04). It may park once on the graph-change question.
- No commit lands a half-written plan, and no tick lands without a pass verdict.

**Ship order.** The order leaves the configured layer order in two places. The graph comes first, because the driver walks it. The plugin's hand-off text and the watcher come after the driver, because they tell the engine session to skip work the driver must already do.

**Top risks:** a round's park or answer could reach another round or the task run, because one clarification folder serves them all and the task row matches parks by their raiser alone; Task 3 reads parks by round and Task 6 writes every park with the round's line. A killed answer-mode writer leaves the tracked test fix plan modified, and a killed tick leaves `RG` ticked on disk alone, so the next launch could park on the working tree or commit a tick with no work; Tasks 2 and 8 prevent both and Task 12 proves it. The engine session could run the gates a second time or skip the round's fixes; Task 14 tells it what `RG` means on a round the driver started, and Task 11 proves where each drive hands off.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_run_gates_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Add the graph the run driver walks for a round's Run gates _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Name the round's Run gates entry and gate key, and undo an uncommitted `RG` tick _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Read the parks of one round's Run gates _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Key the Run gates functions and prompts by gate key and ledger entry _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 5** — Name the round's ledger entry in the not-fixable park _(layer: devscene-flow-host)_ _(points: 10)_
6. [x] **Task 6** — Act on a stopped walk of a round's Run gates _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Run one drive of a round's Run gates _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Name the files an unfinished Run gates step of a round left _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Hold the round's Run gates graph to the documents it duplicates _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Give the user-review engine its Run gates row _(layer: devscene-flow-host)_ _(points: 20)_
11. [x] **Task 11** — Prove a round's Run gates through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Prove that an interrupted Run gates drive of a round loses nothing _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Document the round's Run gates row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
14. [ ] **Task 14** — Tell the engine session what the driver did in a round's Run gates _(layer: plugin)_ _(points: 10)_
15. [ ] **Task 15** — Launch a round's engine session after the driver's Run gates _(layer: cli)_ _(points: 15)_
16. [ ] **Task 16** — Update the text an adopter receives about a driven round's Run gates _(layer: cli)_ _(points: 10)_
17. [ ] **Task 17** — Update the setting's documentation, the graph validation and this repository's script copies _(layer: general)_ _(points: 10)_
18. [ ] **Task 18** — Document the driven Run gates of a round in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says that the driver runs a round's gates and its test fix plan, and where the engine session takes over."*

**Derivation entry A — text about the driven round and where its engine session starts (command).** `git grep -lE "user_review_ui_test_plan\.graph|THE RUN DRIVER STARTED|after the UI-test plan update|UI-test plan update, (at|is)|takes over|steps after the (fixes|UI-test plan)" -- plugin docs schemas cli/README.md cli/src cli/templates package.json README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry B — other text about the run driver and its setting (command).** `git grep -lE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry C — text about a round's Run gates entry, the Run gates graph and gate-keyed artifacts (command).** `git grep -lE "\bRG\b|task_run_gates|Run gates (row|graph)|<gate_key>_round_" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every file each entry reaches appears in a row below. A file this branch edits that no entry reaches may carry a row too.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started — after step 3.** | — | A, B | `change` | Task 14 |
| 2 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4 **A round the run driver started**, §1.5 | — | B | `change` | Task 14 |
| 3 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **On resume** | — | B, C | `change` | Task 14; Override G's `RG` flip point and the D.2 rules stay true, since N and X are counted off the tree by `<gate_key>` |
| 4 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row | — | A, B, C | `change` | Task 14 |
| 5 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a) | — | none | `change` | Task 14; reached by no entry |
| 6 | `plugin/instructions/user_review_fixes_instructions_core.md` | — | C | `no-change` | Phase G as a session runs it; its `<gate_key>` row `review_<n>` is what the driver keys by, held by Task 9 |
| 7 | `plugin/instructions/plan_orchestration_instructions_core.md` | — | C | `no-change` | G.0–G.3 as written; the driver cuts the same G.2 blocks, and the not-fixable routes stay the task run's wording, rendered with `RG` for a round by Task 5 |
| 8 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` | — | B, C | `no-change` | the task run's fork |
| 9 | `plugin/agents/test-fix-plan-writer.md` | — | C | `no-change` | the writer gets the same prompt and returns the same object |
| 10 | `plugin/instructions/clarification_digest_instructions.md`, `improvement_observations_instructions.md`, `task_plan_writing_instructions_autonomous.md` | — | B | `no-change` | closing steps and task-run steps this story does not move; statements true of every driver row |
| 11 | `devscene-flow-host/README.md` | — | A, B, C | `change` | Task 13 |
| 12 | `cli/src/generators/outerLoopScripts.ts` → the graph rows | — | A, B, C | `change` | Task 1 |
| 13 | `cli/README.md`, `cli/templates/scripts/README.md` → the shipped graphs | — | A, B | `change` | Task 16 |
| 14 | `cli/src/config/model.ts` → the setting's doc comment and its reader's | — | B | `change` | Task 16 |
| 15 | `cli/templates/state-dir/flow_progress/README.md` | — | A, B | `change` | Task 16 |
| 16 | `cli/templates/state-dir/test_fix_plans/README.md` | — | C | `change` | Task 16 |
| 17 | `cli/templates/state-dir/test_fix_plan_reviews/README.md`, `test_fix_point_reviews/README.md`, `test_run_logs/README.md` | — | C | `no-change` | they name `<gate_key>`, whose `review_<n>` value already covers a round |
| 18 | `cli/templates/state-dir/ui_test_plans/README.md`, `user_review_fix_plan_point_reviews/README.md` | — | B | `no-change` | the update and the fixes' review files, which this story does not change |
| 19 | `cli/src/config/check.ts`, `cli/src/doctor/checks.ts`, `cli/src/generators/writeProtection.ts` | — | B | `no-change` | key checks, environment checks and the protected `flows/` folder do not name what a round drives |
| 20 | `cli/templates/scripts/lib/run-analytics-report.jq`, `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `improvement_suggestions.md`, `plan_revisions/README.md`, `run_analytics/README.md` | — | B | `no-change` | steps this story does not touch, or statements true of every driver row |
| 21 | `schemas/devscene.config.schema.json` → the setting's description, `schemas/README.md` → the validated graphs | — | A, B | `change` | Task 17 |
| 22 | `package.json` → `validate:graphscene-schema` | — | A | `change` | Task 17 |
| 23 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | B, C | `change` | Task 17 |
| 24 | `docs/development.md` → Gate 3's list of graphs | — | A, C | `change` | Task 17 |
| 25 | `docs/watcher.md` → the shipped files and `### Script-driven planning (opt-in pilot)` | — | A, B, C | `change` | Task 18 |
| 26 | `docs/remote-execution.md` → `### Script-driven planning` and **The walker state.** | — | B | `change` | Task 18 |
| 27 | `docs/flow-graph-walker.md` → `### A user-review round's UI-test plan update` | — | A, B, C | `change` | Task 18 adds a dated record after it; the record stays as written |
| 28 | `docs/instruction-files.md` → `### The fixes loop` | — | A, B | `change` | Task 18 |
| 29 | `docs/cli.md`, `docs/converging-plan-reviews.md`, `docs/github-run-control.md`, `docs/structured-agent-returns.md`, `docs/orchestrator-cost-measurement.md` | — | B | `no-change` | write protection, plan reviews, the progress comment's phases, return blocks and dated measurements |
| 30 | `docs/sandbox-verification.md` | — | C | `no-change` | its `RG1`–`RG3` are registry probe ids, not the ledger entry |
| 31 | `ARCHITECTURE.md`, `ROADMAP.md` | — | B | `no-change` | launch sites and agent tool lists that do not change, and a whole-flow item that stays open because a round's test fixes and closing steps are still the engine session's |
