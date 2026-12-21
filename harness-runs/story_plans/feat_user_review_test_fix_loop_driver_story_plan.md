# Story: Make and review a user-review round's test fixes on the run driver

## Context

With `execution.scriptDrivenPlanning` on, the run driver already runs a headless round's gate rounds and writes, gates and commits its test fix plan. When that plan has open findings it hands off at `RG`, and an engine session makes and reviews the fixes. This story moves those fixes to the driver. The round's Run gates walk gains the reviewed fix loop the round's fixes already use: one implementer dispatch and one review per layer, a failed review sent back to the implementer, a layer's review limit counted from its review files so it holds across a stop, then one commit and one push per fix. When no fix is open the walk returns to `resolve`, which runs the next gate round. The only hand-off left at `RG` is the gate launcher's `in-session` answer.

The loop reuses the task run's fix-loop pieces, keyed by the round's gate key `review_<n>`, and the round fixes' answer, review-limit and open-fix pieces. It writes every park with the round's line, so one round's parks and answers never reach another round or the task run.

Constraints that bind the whole story:

- A task run's test fixes keep their files, parks and commits, and stay unreviewed. Every new parameter defaults to the task run's value.
- With the setting off, the engine session makes a round's test fixes as it does today.
- A round already in progress when this lands gets no migration and no fallback (decided 2026-12-04). It may park once on the graph-change question.
- No commit lands a half-made fix, and no committed fix is made twice.

**Ship order.** The order leaves the configured layer order in three places. The graph change is the eighth task, not the first: once it lands, the round's walk enters the fix loop, so it comes after the pieces the loop needs and just before the task that wires them in. Between it and the agreement and drive-test tasks, the round's existing agreement and drive suites are expected to fail. The plugin's and the CLI's text come after the driver because they say what the driver already does.

**Top risks:** a round's test-fix park or answer could reach another round, another gate round or the task run, because one clarification folder serves them all; Task 3 names each fix with its gate round and its user-review round, Task 2 reads answers by the round's line, and Tasks 4 and 5 write every park with that line. A stopped or killed fix could be committed half-made, made twice, or park the next launch on its own edits; Tasks 6, 7 and 10 restore and rerun it whole and keep its review files, and Task 13 proves it. The review limit could reset on a stop or fail to reset on an answer; Task 9 counts it from the files and Tasks 12 and 13 prove both.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_test_fix_loop_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Name the folder a round's test-fix reviews go in _(layer: devscene-flow-host)_ _(points: 10)_
2. [x] **Task 2** — Read one round's test-fix answers by its round line _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Key the Run gates fix loop by gate key and give a round its reviewed row _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Let a loop park open with a round's line _(layer: devscene-flow-host)_ _(points: 10)_
5. [x] **Task 5** — Park a round's stopped test fix with its round's line _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Start a drive of a round's test fixes as the round's fixes start _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Tell whether an earlier drive left a round's test fix unfinished _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Give the round's Run gates graph the reviewed fix loop _(layer: cli)_ _(points: 10)_
9. [ ] **Task 9** — Make and review a round's test fixes in its Run gates drive _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Hand the round's Run gates row an unfinished test fix _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Hold the round's fix loop to the canonical loop and the documents _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Prove a round's test fixes through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Prove that an interrupted test fix of a round loses nothing _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Document the round's test fixes in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
15. [ ] **Task 15** — Say in the plugin's flow document that the driver makes a round's test fixes, and roll up their assumptions _(layer: plugin)_ _(points: 10)_
16. [ ] **Task 16** — Update the text an adopter receives about a round's test fixes _(layer: cli)_ _(points: 10)_
17. [ ] **Task 17** — Update the setting's documentation and this repository's graph copy _(layer: general)_ _(points: 10)_
18. [ ] **Task 18** — Document the driven test fixes of a round in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says that the driver makes and reviews a round's test fixes, and where the engine session still takes over."*

**Derivation entry A — text saying the driver stops at a round's test fixes, or that the engine session makes them (command).** `git grep -lE "as far as (its|the round's|a round's) test fix|up to (its|the round's|a round's) test fix|engine session (then )?(makes|fixes|takes over|runs the round's further)|(make|making) and (review|reviewing) the open test fixes|round's test fixes" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry B — other text about the run driver and its setting (command).** `git grep -lE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry C — text about a round's Run gates entry, its graph and the test-fix review folder (command).** `git grep -lE "\bRG\b|user_review_run_gates|test_fix_point_reviews|round-hand-off|Run gates (row|graph)" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every file each entry reaches appears in a row below. A file this branch edits that no entry reaches may carry a row too.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row | — | A, B, C | `change` | Task 15 |
| 2 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started — after step 3.** | — | B | `no-change` | "where `RG` is `[ ]`, run Phase G from its G.0" stays true of the one hand-off left, the launcher's `in-session` answer |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4 **A round the run driver started** | — | B | `no-change` | `RG` is `[x]` after a pass in the driver's drive and otherwise `[ ]` for the session's Phase G, which stays true |
| 4 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Per-run statistics / Done summary`, the assumption roll-up ("take their assumptions from the lines opening `**Assumption:** ` in the files under `<fix_finding_dir>`"); **On resume** and the Done summary's counts by `<gate_key>` stay as written | — | B, C | `change` | Task 15 — the roll-up also reads the test fix findings files under `<test_fix_findings_dir>` of every gate round of this round's `<gate_key>`; a pair raised by `user_review_run_gates` is still appended to no session dispatch, and the counts by `<gate_key>` stay true |
| 5 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G`, row `G.4` | — | C | `no-change` | G.0–G.4 as written; the driver keys row `G.4` per round, held by Task 11 |
| 6 | `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup` step 2 | — | C | `no-change` | its `<test_fix_findings_root>` row is the folder the driver keys by, held by Task 11 |
| 7 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 (a) | — | C | `no-change` | the origins it excludes from the writer's prompt are unchanged |
| 8 | `plugin/instructions/clarification_digest_instructions.md`, `improvement_observations_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `task_plan_writing_instructions_autonomous.md` | — | B | `no-change` | closing steps and task-run steps this story does not move |
| 9 | `devscene-flow-host/README.md` → **A user-review round's Run gates.**, **Check 22 for the round's Run gates.** | — | A, B, C | `change` | Task 14 |
| 10 | `cli/src/config/model.ts` → the setting's doc comment and `scriptDrivenPlanningEnabled`'s | — | A, B | `change` | Task 16 |
| 11 | `cli/README.md`, `cli/templates/scripts/README.md` → the shipped graphs | — | B, C | `change` | Task 16 |
| 12 | `cli/templates/state-dir/test_fix_plans/README.md` | — | B | `change` | Task 16 |
| 13 | `cli/templates/state-dir/test_fix_point_reviews/README.md`, `test_fix_plan_reviews/README.md` | — | C | `no-change` | the layer reviewer writes the review files whoever dispatches it, and the plan reviews do not change |
| 14 | `cli/templates/state-dir/flow_progress/README.md` | — | B | `no-change` | "flips the Run gates entry, `RG`, when the round's gates pass" stays true |
| 15 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `improvement_suggestions.md`, `plan_revisions/README.md`, `run_analytics/README.md`, `ui_test_plans/README.md`, `user_review_fix_plan_point_reviews/README.md` | — | B | `no-change` | steps this story does not touch, or statements true of every driver row |
| 16 | `cli/src/generators/outerLoopScripts.ts`, `cli/src/generators/stateDir.ts` | — | B, C | `no-change` | the graph ships under the same name, and `test_fix_point_reviews/` is already created |
| 17 | `cli/src/config/check.ts`, `cli/src/doctor/checks.ts`, `cli/src/generators/writeProtection.ts`, `cli/templates/scripts/lib/run-analytics-report.jq` | — | B | `no-change` | key checks, environment checks, the protected `flows/` folder and analytics do not name what a round drives |
| 18 | `schemas/devscene.config.schema.json` → the setting's description | — | A, B | `change` | Task 17 |
| 19 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | A, B, C | `change` | Task 17 |
| 20 | `scripts/flows/user_review_run_gates.graph.json` | — | none | `change` | Task 17; this repository's copy of the shipped graph, reached by no entry |
| 21 | `schemas/README.md`, `docs/development.md` → Gate 3 | — | C | `no-change` | they list the graph by name, which does not change |
| 22 | `docs/watcher.md` → the shipped files table and `### Script-driven planning (opt-in pilot)` step 5 | — | A, B, C | `change` | Task 18 |
| 23 | `docs/remote-execution.md` → `### Script-driven planning` | — | A, B, C | `change` | Task 18 |
| 24 | `docs/flow-graph-walker.md` → `### A user-review round's Run gates` | — | A, B, C | `change` | Task 18 adds a dated record after it; the record stays as written |
| 25 | `docs/instruction-files.md` → `### The fixes loop` | — | B, C | `change` | Task 18 |
| 26 | `docs/cli.md`, `docs/converging-plan-reviews.md`, `docs/github-run-control.md`, `docs/structured-agent-returns.md`, `docs/orchestrator-cost-measurement.md` | — | B | `no-change` | write protection, plan reviews, the progress comment's phases, return blocks and dated measurements |
| 27 | `ARCHITECTURE.md`, `ROADMAP.md` | — | B | `no-change` | launch sites and agent tool lists that do not change, and a whole-flow item that stays open because a round's closing steps are still the engine session's |
