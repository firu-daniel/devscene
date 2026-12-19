# Story: The run driver surveys the branch for the docs phase

## Context

With the docs phase on, the run driver today hands off at the docs entry on every run. The engine session then makes the survey and every closing step, even when the branch needs no documentation. This branch moves the survey and the commit of its target list to the driver. An engine session starts for this phase only when there are documents to write, and it continues from the committed list.

The driver gets one more row in its phase table, built like the branch-statistics row: a flow graph, its functions, one `docs-writer` session and a ledger entry. Writing, reviewing and committing the documents stays with the engine session until a later branch.

These constraints hold everywhere:

- **Best-effort.** No failure of the survey or of the list's commit blocks or parks the run. The cause is logged and the docs entry is ticked.
- **When in doubt, survey.** The skip rule is a fixed list of paths, and a branch that changed any other path is surveyed. The list turns today's categories into exact entries. General "config" files are left out, because they can change product behaviour.
- **One list format.** The driver and the engine session write the same format, and the run summary reads both with one reader.
- **Docs phase off.** The run behaves as it does today.

One case stays with the engine session: a list that holds only another run's section, such as a user-review round's. The driver then hands off at the docs entry without a survey, so the rules for "changed since the last survey" keep one implementation.

The tasks follow the configured layer order, with the catch-all layer last.

**Top risks:** A wrong skip loses documentation with nobody noticing, so Task 7 tests the list against the instructions and treats a moved file as two paths. An interrupted drive could survey twice or commit two sections, which Task 12 checks through whole drives. A refused list could stay behind in the working copy and block a later branch refresh, which Task 9 guards by clearing both the file and git's index.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as the sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves to `harness-runs/task_plans/feat_docs_survey_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Add the docs-survey flow graph and ship it with the outer-loop scripts _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Take the docs entry in the watcher's driver check and describe the driver's list _(layer: cli)_ _(points: 10)_
3. [x] **Task 3** — Fix the list of paths that need no survey and give the survey its dispatch block _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — State the driver's part of the docs entry in the ledger rules and the flow document _(layer: plugin)_ _(points: 10)_
5. [ ] **Task 5** — Read the docs target list in the flow host's records and build it from templates _(layer: devscene-flow-host)_ _(points: 20)_
6. [ ] **Task 6** — Read `docs.root` and let the flow host tick the docs entry _(layer: devscene-flow-host)_ _(points: 10)_
7. [ ] **Task 7** — Decide from the changed paths whether a branch needs a docs survey _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Dispatch the docs survey and write its answer to the target list _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Check for a survey, commit the target list and tick the docs entry _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Run the docs-survey graph as one driver row _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Give the docs entry its row in the driver's phase table _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Test the docs survey through whole drives _(layer: devscene-flow-host)_ _(points: 15)_
13. [ ] **Task 13** — Describe the docs-survey row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
14. [ ] **Task 14** — Read the run summary's docs line through the shared target-list reader _(layer: devscene-run-report)_ _(points: 15)_
15. [ ] **Task 15** — Carry the graph and the watcher change into this repository's own scripts _(layer: general)_ _(points: 10)_
16. [ ] **Task 16** — Record the docs-survey row in the developer documents _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"With the docs phase on and a product change on the branch, the driver surveys the branch, commits the target list and hands off at the docs entry."* and *"The engine session's docs phase, in the task run and in the user-review fix run, skips its survey by the same fixed list."*

**Derivation entry — documents that list the driver's rows or steps (command).** `git grep -lE "task_run_complete|clarification digest and run-complete step" -- '*.md' '*.txt' 'schemas/*.json' ':!harness-runs' ':!examples'`

**Derivation entry — documents that state the skip rule, the survey dispatch, the list's reader or who ticks the entry (command).** `git grep -lE "Nothing to survey|[Aa]uto-skip|non-product|docs_targets|driver flips|mode: survey|target list.{0,3} is .<branch>_doc_targets" -- '*.md' '*.txt' ':!harness-runs' ':!examples'`

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` (**The phase table.**, **Check 11.**, **Check 14.**, **Check 15.**) | — | first entry, `task_run_complete` | `change` | Task 13 |
| 2 | `docs/config.md` (`execution.scriptDrivenPlanning`) | — | first entry, the Phase D steps | `change` | Task 16 |
| 3 | `docs/development.md` (legs `3g` and `3h`) | — | first entry, `task_run_complete` | `change` | Task 16 |
| 4 | `docs/flow-graph-walker.md` (`## 5. The two drivers`) | — | first entry, `task_run_complete` | `change` | Task 16 |
| 5 | `docs/watcher.md` (**When a launch takes it.**, **The sequence**) | — | first entry, `task_run_complete` | `change` | Task 16 |
| 6 | `plugin/docs/AUTONOMOUS_FLOW.md` (**Routing of the planning loop**, **6. The closing phase**) | — | first entry, `task_run_complete` | `change` | Task 4 |
| 7 | `schemas/devscene.config.schema.json` (`execution.scriptDrivenPlanning`) | — | first entry, the Phase D steps | `change` | Task 15 |
| 8 | `cli/templates/state-dir/docs_catalog/README.md` (the **target list**) | — | second entry, the list's path | `change` | Task 2 |
| 9 | `docs/instruction-files.md` (`### The docs target list`) | — | second entry, `docs_targets` | `change` | Task 16 |
| 10 | `plugin/agents/docs-writer.md` (**Survey (`mode: survey`)**) | — | second entry, `mode: survey` | `change` | Task 3 |
| 11 | `plugin/instructions/docs_phase_instructions.md` (**Nothing to survey.**, `## Loop` step 1) | — | second entry, `Nothing to survey` | `change` | Task 3 |
| 12 | `plugin/instructions/autonomous_pause_and_ledger.md` (`Ds`, `Do` and `Dc` flipped by the driver; `### 1.6`) | — | second entry, `driver flips` | `change` | Task 4 |
| 13 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` (**Phase D's five entries**, `Dd`) | — | second entry, `auto-skip` | `change` | Task 4 |
| 14 | `docs/run-phases-graph-research/02-function-nodes.md` (**Docs auto-skip**) | — | second entry, `auto-skip` | `no-change` | a dated research record of the tree as it was |
| 15 | `docs/run-phases-graph-research/04-orchestrator-judgement.md` (**Docs phase auto-skip**) | — | second entry, `auto-skip` | `no-change` | a dated research record; this branch does what it suggests |
| 16 | `docs/run-phases-graph-research/reviews/02-function-nodes.md` | — | second entry | `no-change` | a review of row 14's record |
| 17 | `docs/team-features-research/04-licensing-by-placement.md` (**BSL 1.1**) | — | second entry, "non-production use" | `no-change` | a licence term, unrelated to the docs phase |
| 18 | `docs/work-report-research/docs-writer.md` | — | second entry, `mode: survey` | `no-change` | a dated research record |
