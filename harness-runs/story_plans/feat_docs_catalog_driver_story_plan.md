# Story: The run driver writes a docs catalog run's documents

## Context

With `execution.scriptDrivenPlanning` and `phases.docs` on, the run driver already starts a headless docs catalog run. This story has it go on through the checklist: each open entry but the `INDEX` is written, reviewed, revised where its review fails, and committed with its box ticked. An engine session then builds the index and ends the run.

The driver already does this work for the docs phase of a task run and of a user-review round. The catalog run reuses that phase's agent executor, progress record and file helpers. It gets a graph, a checklist reader and commit rules of its own, because its record of progress is the checklist, not a target list.

These constraints bind the whole story:

- The checklist's boxes stay the run's only committed record of progress. No flow-progress ledger and no observations file is written.
- Every launch checks and screens the checklist again, then takes its next step from what is on disk. A changed graph therefore never parks the run.
- An entry that cannot be written or committed keeps its box open and ends the run, with no engine session. The next launch tries it again.
- Every commit that ticks a box holds that entry's document.
- The docs phase of task runs and user-review rounds behaves as it does today, and so does a docs catalog run with the setting off.
- The `INDEX`, the end of the run and the end-of-run checks stay with the engine session.
- Nothing migrates a run already in progress.

The copies this repository keeps of its own shipped files, under `scripts/` and `harness-runs/`, are re-rendered in a separate commit after the merge. No task edits them.

**Ship order.** The order departs from the configured layer order where a contract must land before its reader. The commit kind, the dispatch blocks and the graph ship before the Python that uses them. The watcher follows the Python whose answer it reads. The catch-all layer is last.

**Top risks:** A driver killed between the tick and the commit leaves a ticked checklist on disk, which the start's own commit of an edited checklist would then land without the document; Task 5 undoes such a tick and Task 12 runs that before the start. Sharing the docs phase's code could change task runs and rounds; Tasks 6 and 8 guard that by leaving their suites' expectations untouched. A resume that trusts a stale progress record could commit a half-written document; Task 9 checks the record against the document and Task 15 proves it through whole drives.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

1. [ ] **Task 1** — Add the commit kind for a docs catalog document _(layer: cli)_ _(points: 15)_
2. [ ] **Task 2** — Give the catalog loop its three dispatch blocks _(layer: plugin)_ _(points: 10)_
3. [ ] **Task 3** — Ship the `docs_catalog_documents` graph _(layer: cli)_ _(points: 10)_
4. [ ] **Task 4** — Read the docs checklist and its entries _(layer: devscene-flow-host)_ _(points: 15)_
5. [ ] **Task 5** — Tick a checklist entry and undo a tick no commit holds _(layer: devscene-flow-host)_ _(points: 10)_
6. [ ] **Task 6** — Let the documents executor serve a catalog run _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Build the catalog prompts _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Share the needs-review entries and append parity gaps _(layer: devscene-flow-host)_ _(points: 15)_
9. [ ] **Task 9** — Choose the next step of a docs catalog run _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Commit an entry, or leave it open with its cause _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Run the documents graph as one row _(layer: devscene-flow-host)_ _(points: 15)_
12. [ ] **Task 12** — Drive the documents row after the start _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Prove the documents through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Prove an entry left open ends the run _(layer: devscene-flow-host)_ _(points: 15)_
15. [ ] **Task 15** — Prove an interrupted run goes on at its step _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Describe the documents row in the flow host README _(layer: devscene-flow-host)_ _(points: 8)_
17. [ ] **Task 17** — Read the driver's `unfinished` stop in the watcher _(layer: cli)_ _(points: 15)_
18. [ ] **Task 18** — Update the shipped descriptions of the driver _(layer: cli)_ _(points: 8)_
19. [ ] **Task 19** — Validate the graph and update the setting's reference _(layer: general)_ _(points: 10)_
20. [ ] **Task 20** — Document the driven docs catalog run _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what the driver does in a docs catalog run, and where the engine session takes over."*

Research records under `docs/*-research/`, the frozen capture under `examples/` and per-branch run artifacts under `harness-runs/` are outside both entries' pathspecs: they record what was true on their date.

**Derivation entry 1, documents that describe a docs catalog run, its graph or its commit kind (command).** `git grep -lE "docs_catalog_setup|docs-document|docs engine|docs catalog run|docs run|branch-start-docs-autonomous|<branch>_docs\.md|next: checklist" -- "*.md" "*.txt" "*.schema.json" ":(exclude)examples" ":(exclude,glob)docs/*-research/**" ":(exclude,glob)harness-runs/*/*_*" ":(exclude,glob)harness-runs/*/*/**"`

**Derivation entry 2, documents that name the setting (command).** `git grep -lF "scriptDrivenPlanning" -- "*.md" "*.schema.json" ":(exclude)examples" ":(exclude,glob)docs/*-research/**" ":(exclude,glob)harness-runs/*/*_*" ":(exclude,glob)harness-runs/*/*/**"`

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Resume`, `## Per-entry loop` | — | entry 1 | `change` | Task 2 |
| 2 | `devscene-flow-host/README.md` → **A docs catalog run's start.**, **The phase table.** and the command's answers | — | entry 1 | `change` | Task 16 |
| 3 | `cli/README.md` → the paragraph on the graphs only the run driver walks | — | entry 1 | `change` | Task 18 |
| 4 | `cli/templates/scripts/README.md` → the same list | — | entry 1 | `change` | Task 18 |
| 5 | `cli/templates/state-dir/docs_catalog/README.md` → the checklist's paragraphs | shipped template | entries 1, 2 | `change` | Task 18 |
| 6 | `schemas/README.md` → the list of validated graphs | — | entry 1 | `change` | Task 19 |
| 7 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` | — | entries 1, 2 | `change` | Task 19 |
| 8 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | entries 1, 2 | `change` | Task 19 |
| 9 | `docs/development.md` → the leg `3g` list of graphs | — | entry 1 | `change` | Task 19 |
| 10 | `docs/flow-graph-walker.md` → `### The start of a docs catalog run` and a new section after it | — | entries 1, 2 | `change` | Task 20 |
| 11 | `docs/watcher.md` → `## 2. The scripts`, **The sequence for a docs catalog run.** and the exit table | — | entries 1, 2 | `change` | Task 20 |
| 12 | `docs/instruction-files.md` → `### The docs-catalog loop` | — | entries 1, 2 | `change` | Task 20 |
| 13 | `docs/remote-execution.md` → *"On a docs catalog run the driver does the start alone"* | — | entries 1, 2 | `change` | Task 20 |
| 14 | `plugin/docs/AUTONOMOUS_FLOW.md` → `## The wiring table`, the documentation entry point's row | — | entry 1 | `change` | Task 2 |
| 15 | `.claude/context/conventions.md` → `## Commit-message policy` | — | entry 1 | `no-change` | a conventions document; its table and its built-subject rule omit the new commit kind, reported as `corpus_staleness` |
| 16 | `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` | — | entry 1 | `no-change` | a conventions document; its engine-row rule asks every row for a resolved check, which the `docs` engine's row has none of because it owns no ledger entry; reported as `corpus_staleness`. The rule's other two items, the table row and the runner, hold and are Task 12's |
| 17 | `plugin/commands/branch-start-docs-autonomous.md` | — | entry 1 | `no-change` | the hand-off sentence and the skip it controls are unchanged; the loop starts at the first open entry |
| 18 | `plugin/commands/branch-status.md` | — | entry 1 | `no-change` | a docs catalog run still keeps its checklist and prints no ledger line |
| 19 | `plugin/instructions/prompt_injection_screen.md` | — | entry 1 | `no-change` | the screen does not change |
| 20 | `plugin/instructions/untrusted_input.md` | — | entry 1 | `no-change` | already names the checklist and each entry blob as task data |
| 21 | `docs/outer-loop-verification.md` → the `docs` row | — | entry 1 | `no-change` | a record of measured prompts |
| 22 | `docs/retrieval.md` | — | entry 1 | `no-change` | says which agents query the index; neither docs agent does |
| 23 | `cli/templates/state-dir/autonomous_inbox/README.md` | shipped template | entry 1 | `no-change` | says where a dropped checklist lands |
| 24 | `harness-runs/autonomous_inbox/README.md` | self-adopted copy of row 23 | entry 1 | `no-change` | its template does not change |
| 25 | `ARCHITECTURE.md` → the launch-vector paragraph | — | entry 2 | `no-change` | states how a node session is launched, for every engine alike |
| 26 | `docs/cli.md` → the `flow-host` check | — | entry 2 | `no-change` | grades the environment, not the engines that use it |
| 27 | `docs/converging-plan-reviews.md` | — | entry 2 | `no-change` | about fix planning in a user-review round |
| 28 | `cli/templates/state-dir/clarification_digests/README.md` | shipped template | entry 2 | `no-change` | a docs catalog run writes no digest |
| 29 | `cli/templates/state-dir/flow_progress/README.md` | shipped template | entry 2 | `no-change` | a docs catalog run has no ledger |
| 30 | `cli/templates/state-dir/improvement_observations/README.md` | shipped template | entry 2 | `no-change` | this run writes no such file |
| 31 | `cli/templates/state-dir/improvement_suggestions.md` | shipped template | entry 2 | `no-change` | same reason as row 30 |
| 32 | `cli/templates/state-dir/plan_revisions/README.md` | shipped template | entry 2 | `no-change` | about fix plans |
| 33 | `cli/templates/state-dir/test_fix_plans/README.md` | shipped template | entry 2 | `no-change` | about test fix plans |
| 34 | `cli/templates/state-dir/ui_test_plans/README.md` | shipped template | entry 2 | `no-change` | about UI-test plans |
| 35 | `cli/templates/state-dir/user_review_fix_plan_point_reviews/README.md` | shipped template | entry 2 | `no-change` | about a round's fixes |
| 36 | `harness-runs/clarification_digests/README.md` | self-adopted copy of row 28 | entry 2 | `no-change` | its template does not change |
| 37 | `harness-runs/flow_progress/README.md` | self-adopted copy of row 29 | entry 2 | `no-change` | its template does not change |
| 38 | `harness-runs/improvement_observations/README.md` | self-adopted copy of row 30 | entry 2 | `no-change` | its template does not change |
| 39 | `harness-runs/improvement_suggestions.md` | self-adopted copy of row 31 | entry 2 | `no-change` | its template does not change |
| 40 | `harness-runs/plan_revisions/README.md` | self-adopted copy of row 32 | entry 2 | `no-change` | its template does not change |
| 41 | `harness-runs/test_fix_plans/README.md` | self-adopted copy of row 33 | entry 2 | `no-change` | its template does not change |
| 42 | `harness-runs/user_review_fix_plan_point_reviews/README.md` | self-adopted copy of row 35 | entry 2 | `no-change` | its template does not change |
