# Story: The run driver starts a docs catalog run

## Context

With `execution.scriptDrivenPlanning` and `phases.docs` on, the run driver starts a headless docs catalog run, local or in a GitHub job. It checks that the branch's checklist is there and runs the prompt-injection screen over it. An engine session then goes on at the first open checklist entry. That session still writes, reviews and commits every document, builds the index and ends the run.

These constraints bind the whole story:

- The checklist's boxes stay the run's only record of progress. No flow-progress ledger is written, and no improvement observations file, since today's run writes neither.
- The start keeps nothing between launches. Every launch walks its graph from the beginning, so a graph change, a stop or a lost session costs a repeated screen and never a park.
- Only the screen parks the run. A missing checklist fails the run with the file named in its log.
- The driver runs no end-of-run checks for this run and always hands off to the engine session, even when no entry is open.
- Nothing migrates a run already in progress.
- Task runs and user-review rounds behave as they do today.

The copies this repository keeps of its own shipped files, under `scripts/` and `harness-runs/`, are re-rendered in a separate commit after the merge, as after every earlier driver branch. No task edits them.

**Ship order.** The order departs from the configured layer order where a contract must land before its reader. The graph ships before the Python that loads it. The Python and the plugin command ship before the watcher, whose change turns the feature on. The catch-all layer is last.

**Top risks:** The screen's cycle ends today only because each pass is written to a ledger, and this run has none, so a wrong exit would dispatch the reviewer without end; Task 2 guards it. The shared engine loop and exit classification also serve task runs and rounds, so a careless change there would alter them; Tasks 5 and 12 guard that with cases for those engines. The hand-off sentence is read by a plugin command, and a mismatch would make the session screen again; Task 11 holds the two texts together.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

1. [x] **Task 1** — Ship the `docs_catalog_setup` graph _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — End the screen's cycle for an engine with no ledger _(layer: devscene-flow-host)_ _(points: 15)_
3. [x] **Task 3** — Check the checklist and stop the setup row when it is missing _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Register the `docs` engine and its setup row _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Drive a docs catalog run's start and hand off at the checklist _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Accept `--engine docs` in the run driver command _(layer: devscene-flow-host)_ _(points: 10)_
7. [x] **Task 7** — Prove the start through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Prove an interrupted start is made again _(layer: devscene-flow-host)_ _(points: 15)_
9. [x] **Task 9** — Describe the docs engine in the flow host README _(layer: devscene-flow-host)_ _(points: 8)_
10. [x] **Task 10** — Let the docs command skip what the driver did _(layer: plugin)_ _(points: 8)_
11. [x] **Task 11** — Launch the driver for a docs catalog run from the watcher _(layer: cli)_ _(points: 20)_
12. [x] **Task 12** — Classify a driven docs catalog run by its checklist alone _(layer: cli)_ _(points: 15)_
13. [x] **Task 13** — Update the shipped descriptions of the driver _(layer: cli)_ _(points: 8)_
14. [ ] **Task 14** — Validate the graph and update the setting's reference _(layer: general)_ _(points: 10)_
15. [ ] **Task 15** — Document the driven start of a docs catalog run _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what the driver does in a docs catalog run, and where the engine session takes over."*

Research records under `docs/*-research/`, the frozen capture under `examples/` and per-branch run artifacts under `harness-runs/` are outside every entry's pathspec: they record what was true on their date.

**Derivation entry 1, documents that list the driver's setup graphs (command).** `git grep -lF "user_review_setup" -- "*.md" ":(exclude,glob)harness-runs/*/*/**" ":(exclude,glob)harness-runs/*/*_*" ":(exclude)examples" ":(exclude,glob)docs/*-research/**"`

**Derivation entry 2, documents that name the setting (command).** `git grep -lF "scriptDrivenPlanning" -- "*.md" "*.schema.json" ":(exclude)examples" ":(exclude,glob)docs/*-research/**" ":(exclude,glob)harness-runs/*/*_*" ":(exclude,glob)harness-runs/*/*/**"`

**Derivation entry 3, documents that describe a docs catalog run (command).** `git grep -lE "branch-start-docs-autonomous|<branch>_docs\.md|docs catalog run|docs engine|docs run" -- "*.md" ":(exclude)examples" ":(exclude,glob)docs/*-research/**" ":(exclude,glob)harness-runs/*/*_*" ":(exclude,glob)harness-runs/*/*/**"`

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` → **The phase table.**, **The run driver.** | — | entry 1 | `change` | Task 9 |
| 2 | `plugin/commands/branch-start-docs-autonomous.md` → `## Steps` | — | entry 3 | `change` | Task 10 |
| 3 | `plugin/docs/AUTONOMOUS_FLOW.md` → `## The wiring table`, the documentation entry point's row | — | entries 1, 3 | `change` | Task 10 |
| 4 | `cli/README.md` → the paragraph naming *"eleven graphs only the run driver walks"* | — | entry 1 | `change` | Task 13 |
| 5 | `cli/templates/scripts/README.md` → *"all eleven read by the run driver only"* | — | entry 1 | `change` | Task 13 |
| 6 | `cli/templates/state-dir/docs_catalog/README.md` → the checklist's paragraphs | shipped template | entries 2, 3 | `change` | Task 13 |
| 7 | `schemas/README.md` → the list of validated graphs | — | entry 1 | `change` | Task 14 |
| 8 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` | — | entry 2 | `change` | Task 14 |
| 9 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | entries 2, 3 | `change` | Task 14 |
| 10 | `docs/development.md` → the leg `3g` list of graphs | — | entries 1, 3 | `change` | Task 14 |
| 11 | `docs/flow-graph-walker.md` → `## 5. The two drivers` | — | entries 1, 2 | `change` | Task 15 |
| 12 | `docs/watcher.md` → `## 2. The scripts`, `### Script-driven planning (opt-in pilot)` | — | entries 1, 2, 3 | `change` | Task 15 |
| 13 | `docs/instruction-files.md` → `## 1. Who cites each shared module`, `### The docs-catalog loop` | — | entries 1, 2, 3 | `change` | Task 15 |
| 14 | `docs/remote-execution.md` → *"A job takes script-driven planning on the same terms as a local run"* | — | entries 2, 3 | `change` | Task 15 |
| 15 | `ARCHITECTURE.md` → the launch-vector paragraph | — | entry 2 | `no-change` | states how a node session is launched, for every engine alike |
| 16 | `docs/cli.md` → the `flow-host` check | — | entry 2 | `no-change` | grades the environment, not the engines that use it |
| 17 | `docs/converging-plan-reviews.md` | — | entry 2 | `no-change` | about fix planning in a user-review round |
| 18 | `docs/outer-loop-verification.md` → the `docs` row | — | entry 3 | `no-change` | a record of measured prompts; the prompt it quotes is unchanged with the driver off |
| 19 | `docs/retrieval.md` | — | entry 3 | `no-change` | says which agents query the index; the start adds no agent that does |
| 20 | `plugin/commands/branch-status.md` | — | entry 3 | `no-change` | a docs catalog run still keeps its checklist and prints no ledger line |
| 21 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | entry 3 | `no-change` | the loop already starts at the first open entry and names neither the checklist check nor the screen |
| 22 | `plugin/instructions/prompt_injection_screen.md` | — | entry 3 | `no-change` | runs at the point the engine command names, and that command carries the skip |
| 23 | `plugin/instructions/untrusted_input.md` | — | entry 3 | `no-change` | the checklist stays task data |
| 24 | `cli/templates/state-dir/autonomous_inbox/README.md` | shipped template | entry 3 | `no-change` | says where a dropped checklist lands |
| 25 | `cli/templates/state-dir/clarification_digests/README.md` | shipped template | entry 2 | `no-change` | a docs catalog run writes no digest |
| 26 | `cli/templates/state-dir/flow_progress/README.md` | shipped template | entry 2 | `no-change` | a docs catalog run has no ledger, driven or not |
| 27 | `cli/templates/state-dir/improvement_observations/README.md` | shipped template | entry 2 | `no-change` | scoped to a delivery run and a round; this run writes no such file |
| 28 | `cli/templates/state-dir/improvement_suggestions.md` | shipped template | entry 2 | `no-change` | same reason as row 27 |
| 29 | `cli/templates/state-dir/plan_revisions/README.md` | shipped template | entry 2 | `no-change` | about fix plans |
| 30 | `cli/templates/state-dir/test_fix_plans/README.md` | shipped template | entry 2 | `no-change` | about test fix plans |
| 31 | `cli/templates/state-dir/ui_test_plans/README.md` | shipped template | entry 2 | `no-change` | about UI-test plans |
| 32 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | shipped template | entry 2 | `no-change` | about a round's fixes |
| 33 | `harness-runs/autonomous_inbox/README.md` | self-adopted copy of row 24 | entry 3 | `no-change` | its template does not change |
| 34 | `harness-runs/clarification_digests/README.md` | self-adopted copy of row 25 | entry 2 | `no-change` | its template does not change |
| 35 | `harness-runs/flow_progress/README.md` | self-adopted copy of row 26 | entry 2 | `no-change` | its template does not change |
| 36 | `harness-runs/improvement_observations/README.md` | self-adopted copy of row 27 | entry 2 | `no-change` | its template does not change |
| 37 | `harness-runs/improvement_suggestions.md` | self-adopted copy of row 28 | entry 2 | `no-change` | its template does not change |
| 38 | `harness-runs/plan_revisions/README.md` | self-adopted copy of row 29 | entry 2 | `no-change` | its template does not change |
| 39 | `harness-runs/test_fix_plans/README.md` | self-adopted copy of row 30 | entry 2 | `no-change` | its template does not change |
| 40 | `harness-runs/user_review_fix_plan_point_reviews/README.md` | self-adopted copy of row 32 | entry 2 | `no-change` | its template does not change |
