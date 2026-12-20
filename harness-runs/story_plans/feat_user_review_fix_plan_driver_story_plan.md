# Story: Write, review and commit a user-review round's fix plan on the run driver

## Context

A user-review round is a fix cycle over a person's hands-on review of a finished branch. With `execution.scriptDrivenPlanning` on, the run driver already starts a headless round: it checks the review file, writes the ledger, screens the untrusted input and checks the working tree. An engine session then does everything else, fix planning included.

This story moves fix planning to the driver. The driver has the fix plan written, reviewed by the architecture reviewer and, where parity is on, by the parity reviewer, revised until both pass, and committed. The engine session then starts at implementing the fixes.

Fix planning becomes one new graph and one new row of the driver's table for user-review rounds. The row owns the ledger entries `R1` and `R2`.

Constraints that bind the whole story:

- A piece of work and its ledger tick land in one commit.
- A resume never resets the review limit. The rounds already made count, whatever state was lost. Only a person's answer starts the limit again.
- The plan is committed as soon as the writer returns it, so a stop in the middle of a review never costs a written plan.
- A task run behaves as it does today. With the setting off, the engine session writes the fix plan as it does today.
- A round already in progress when this lands gets no migration and no fallback. It may park once on the graph-change question.
- The fixes, the UI-test plan update, Run gates, the closing steps, the docs catalog run and the supervised and semi-autonomous flows stay as they are.

**Ship order.** The order leaves the configured layer order in two places. The plugin's dispatch blocks, a wider GraphScene check and the graph come first, because the driver cuts its prompts from the blocks and walks the graph, which loads only under the wider check. The plugin's hand-off text and the watcher come after the driver, because they tell the engine session to skip work the driver must already do.

**Top risks:** a lost walk could reset or miscount the five-round limit, because every fix-plan revision leaves a note and the existing rebuild reads a missing note as a fresh start; Tasks 3 and 5 guard this with a committed record of the applied answers. The driver's own uncommitted work could park the next launch on the working-tree check, which Task 10 prevents and Task 12 proves. An answer could reach the wrong phase or the wrong round, which Tasks 3 and 5 prevent by naming the fix plan in every park.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_user_review_fix_plan_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Put the fix-plan loop's dispatch prompts in one section of its core _(layer: plugin)_ _(points: 10)_
2. [x] **Task 19** — Let a review loop's writer reach its round through function nodes _(layer: graphscene)_ _(points: 15)_
3. [x] **Task 2** — Add the graph the run driver walks to plan a round's fixes _(layer: cli)_ _(points: 15)_
4. [x] **Task 3** — Read a round's fix-plan paths, its parks and its applied answers _(layer: devscene-flow-host)_ _(points: 20)_
5. [x] **Task 4** — Commit the lessons, the draft, each review round and the finished fix plan _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 5** — Decide where a fix-planning walk enters _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 6** — Build the fix-planning prompts and check what the writer left _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 7** — Act on a stopped fix-planning walk: parks, pauses and the hand-off _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 8** — Run one drive of the fix-planning row _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 9** — Hold the fix-planning graph to the documents it duplicates _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 10** — Give the user-review engine its fix-planning row _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 11** — Prove fix planning through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 12** — Prove that an interrupted fix planning continues from its commits _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 13** — Document fix planning in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
15. [ ] **Task 14** — Let the engine session start at implementing the fixes _(layer: plugin)_ _(points: 15)_
16. [ ] **Task 15** — Launch a round's engine session at the fixes _(layer: cli)_ _(points: 15)_
17. [ ] **Task 16** — Update the text an adopter receives about a driven round _(layer: cli)_ _(points: 8)_
18. [ ] **Task 17** — Update the setting's documentation, the graph validation and this repository's script copies _(layer: general)_ _(points: 10)_
19. [ ] **Task 18** — Document driven fix planning in the developer documents _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says that the driver does a round's fix planning, and where the engine session takes over."*

**Derivation entry A — text naming the round's setup graph, beside which the new graph is listed (command).** `git grep -nE "user_review_setup" -- plugin docs schemas cli/README.md cli/templates package.json README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.graph.json" ":!*.sh"`

**Derivation entry B — text about a round's start and the hand-off (command).** `git grep -nE "fix planning on|at fix planning|from fix planning|RUN DRIVER STARTED|round's start|start of a (user-review )?round|starts? (a|the|every headless) (user-review )?round|[Aa] round the run driver started|round the run driver|phase table is empty|next: R1" -- plugin docs schemas cli/README.md cli/src cli/templates README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ":!docs/*research*" ":!*.sh" ":!*.graph.json"`

**Derivation entry C — other text about the run driver and its setting (command).** `git grep -nE "scriptDrivenPlanning|devscene-run-driver|[Ss]cript-driven|run driver" -- plugin docs/github-run-control.md docs/cli.md docs/instruction-files.md docs/converging-plan-reviews.md cli/templates cli/README.md README.md ARCHITECTURE.md ROADMAP.md ":!*.sh" ":!*.json"`

**Derivation entry D — text about the fix-plan loop's revision notes and their folder (command).** `git grep -nE "fix_plan_<N>_revision|plan_revisions" -- plugin docs cli/templates ":!docs/*research*" ":!*.sh" ":!*.json"`

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every site each entry reaches appears as a row below. A source-code hit is not a corpus site, except the setting's doc comment. A row groups a file's hits when one disposition holds for all of them, or names the part that changes. Files this branch edits that no entry reaches do not need a row.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/user_review_fix_plan_writing_instructions_core.md` → the dispatch prompts | — | D | `change` | Task 1 |
| 2 | `plugin/commands/branch-start-user-review-fix-autonomous.md` → **A round the run driver started** | — | B, C | `change` | Task 14 |
| 3 | `plugin/instructions/autonomous_pause_and_ledger.md` → §1.4 and §1.5 | — | B, C | `change` | Task 14; its task-engine driver lines stay true |
| 4 | `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → Override 2 and Override 4 | — | B, C, D | `change` | Task 14; its commit overrides stay true for a session that plans |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md` → the hands-on-review entry point row | — | A, B, C | `change` | Task 14; its other driver statements describe task-run phases |
| 6 | `plugin/instructions/improvement_observations_instructions.md` → the script-driven path | — | B, C | `no-change` | says to add no entry the driver already reports, which covers fix planning too |
| 7 | `plugin/instructions/clarification_digest_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `task_plan_writing_instructions_autonomous.md` | — | C, D | `no-change` | task-run steps |
| 8 | `plugin/instructions/task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_semi_autonomous.md`, `plugin/agents/task-plan-writer.md`, `plugin/agents/task-plan-reviewer.md` | — | D | `no-change` | the task-plan loop |
| 9 | `plugin/agents/user-review-fix-plan-writer.md`, `architecture-reviewer.md`, `business-parity-reviewer.md` | — | D | `no-change` | the prompts and the note path they describe keep their text |
| 10 | `devscene-flow-host/README.md` → the engines, the round's start, the phase table, the graph checks and the command line | — | A, B | `change` | Task 13 |
| 11 | `cli/README.md` and `cli/templates/scripts/README.md` → the shipped graphs | — | A, B, C | `change` | Task 16 |
| 12 | `cli/templates/state-dir/flow_progress/README.md` → who writes a round's entries | — | B, C | `change` | Task 16 |
| 13 | `cli/templates/state-dir/plan_revisions/README.md` | — | D | `change` | Task 16 |
| 14 | `cli/templates/state-dir/clarification_digests/README.md`, `docs_catalog/README.md`, `improvement_observations/README.md`, `improvement_suggestions.md`, `run_analytics/README.md` | — | C | `no-change` | steps fix planning does not touch, or statements true of every driver row |
| 15 | `cli/src/config/model.ts` → the setting's doc comment and its reader's | — | B | `change` | Task 16 |
| 16 | `schemas/devscene.config.schema.json` → the setting's description, and `schemas/README.md` → the validated graphs | — | A, B | `change` | Task 17 |
| 17 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | B | `change` | Task 17 |
| 18 | `docs/config.md` → the `forge` row | — | B | `no-change` | what starts a round, not who runs it |
| 19 | `docs/development.md` → Gate 3's list of graphs | — | A | `change` | Task 17 |
| 20 | `docs/development.md` → the mention check | — | B | `no-change` | a reply's wording |
| 21 | `docs/watcher.md` → the shipped-files table and the script-driven planning section | — | A, B | `change` | Task 18 |
| 22 | `docs/remote-execution.md` → the script-driven planning section and the state bundle's walker state | — | B, D | `change` | Task 18 |
| 23 | `docs/remote-execution.md` → push retries, closing a run, planning drafts in the bundle, the old workflow note | — | B, D | `no-change` | none depends on who plans the fixes |
| 24 | `docs/flow-graph-walker.md` → `### The start of a user-review round` | — | A, B | `change` | Task 18 adds a dated record after it and marks what it supersedes; the record stays as written |
| 25 | `docs/flow-graph-walker.md` → the macOS launcher record | — | B | `no-change` | a Run gates round |
| 26 | `docs/instruction-files.md` → the citer lists and the fix-plan loop's authoring notes | — | A, C | `change` | Task 18 |
| 27 | `docs/converging-plan-reviews.md` → the resumed session, the round counter and the known debt | — | D | `change` | Task 18 |
| 28 | `docs/github-run-control.md` | — | B, C | `no-change` | what starts a round, and a budget stop that stays silent |
| 29 | `docs/cli.md` | — | B, C | `no-change` | comment commands, write protection and environment checks |
| 30 | `README.md` and `ARCHITECTURE.md` | — | B, C | `no-change` | what starts a round, and launch sites that do not change |
| 31 | `ROADMAP.md` → the script-driven rows | — | C | `no-change` | the whole-flow item stays open, since the fixes are still the engine session's |
| 32 | `package.json` → `validate:graphscene-schema` | — | A | `change` | Task 17 |
