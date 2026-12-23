# Story: The run driver builds a docs catalog run's INDEX and ends the run

## Context

A headless docs catalog run (`/devscene:branch-start-docs-autonomous`) walks a checklist of documents whose final entry is the `INDEX`. With `execution.scriptDrivenPlanning` and `phases.docs` on, the run driver writes every other entry and then hands the run to an engine session, which builds the index and ends the run, with no end-of-run check. This story moves the rest into the driver: the index is written, reviewed, revised and committed like any other entry, the configured `endOfRunChecks` run, and no engine session starts. The hand-off is removed with the text that serves it.

What binds the whole story: the checklist's boxes stay the run's only committed record of progress, and no flow-progress ledger is written. A graph changed between two launches never parks the run. This work is unreleased, so there is no migration and no fallback. Task runs, user-review rounds, runs with the switch or the docs phase off, and runs typed in a terminal keep today's behaviour. The run summary's section for such a run is a later branch's.

The index needs no graph nodes of its own. It is one more entry for the existing documents graph, with its own prompt text and its own way of being recognised, so every route for a failed review, a reported instruction, a refused commit and an interruption is the one the other entries already use. The end-of-run step exists and runs whenever a drive ends with nothing left open, so the driver only has to end that way.

The self-adopted copies under `scripts/` are not edited here. This repository re-renders them in a separate change after the merge, as it did for the two docs catalog branches before this one.

Tasks ship in the configured layer order, with the catch-all layer last.

**Top risks:** a finished checklist could be reported as completed while the checks are still owed, which Task 1 guards in the watcher's classification and Task 13 through whole drives. The box could be ticked for a document that is not the index, or without the index in the commit, which Tasks 6 and 8 guard with a strict recognition rule and Tasks 11 and 12 show at the commit. An interrupted fix that edited the checklist could reopen a committed box and start a docs agent, which Task 9 prevents.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom; the commit step flips each one to `[x]` as that task's commit lands. **Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none: an implementer never changes a marker here, and never edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets inside per-task files) are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_docs_catalog_index_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Classify a docs run whose end-of-run checks are owed as unfinished _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Remove the docs run's hand-off to an engine session from the watcher _(layer: cli)_ _(points: 20)_
3. [x] **Task 3** — Describe the driver's whole docs run in the shipped templates and the config model _(layer: cli)_ _(points: 10)_
4. [x] **Task 4** — Give the INDEX its own dispatch blocks in the docs loop _(layer: plugin)_ _(points: 10)_
5. [x] **Task 5** — Remove the driver-started paragraph from the docs command and its descriptions _(layer: plugin)_ _(points: 8)_
6. [x] **Task 6** — Recognise the checklist's INDEX entry and read the names its prompt needs _(layer: devscene-flow-host)_ _(points: 10)_
7. [x] **Task 7** — Build the INDEX prompts from the plugin's blocks _(layer: devscene-flow-host)_ _(points: 15)_
8. [x] **Task 8** — Take, commit and leave the INDEX as the checklist's last entry _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — End a docs drive at done so the end-of-run checks run _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — Move the existing docs drive suites to the new ending _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 11** — Show the INDEX through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
12. [x] **Task 12** — Show an interrupted INDEX through whole drives _(layer: devscene-flow-host)_ _(points: 15)_
13. [x] **Task 13** — Show a docs run's end-of-run checks through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
14. [x] **Task 14** — Update the flow host README _(layer: devscene-flow-host)_ _(points: 10)_
15. [ ] **Task 15** — Update the watcher and remote-execution documents _(layer: general)_ _(points: 15)_
16. [ ] **Task 16** — Record the decision and update the maintainer documents _(layer: general)_ _(points: 15)_
17. [ ] **Task 17** — Update the configuration reference and the schema _(layer: general)_ _(points: 8)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation, the configuration reference included, says that the driver runs a docs catalog run from start to end and that such a run gets the end-of-run checks. No description of the removed hand-off is left where it describes current behaviour."*

**Derivation entry — corpus files (command).** Re-run verbatim from the repository root:

```
git grep -lE "docs[- ]catalog run|docs run|THE RUN DRIVER STARTED THIS DOCS RUN|NEXT_CHECKLIST|next: checklist|docs_catalog_documents|docs engine|endOfRunChecks|end-of-run check" -- "*.md" "*.txt" "schemas/*.json" "cli/templates/scripts/flows/*.json" ":!harness-runs" ":!docs/*research*" ":!examples" ":!CHANGELOG.md"
```

The excluded trees are dated records: run artifacts, research, the example's frozen capture and the release history.

**Derivation entry — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states that an engine session builds the `INDEX`, or that a docs catalog run gets no end-of-run checks.

**Closure invariant:** every site either entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/conventions.md` → `## Commit-message policy` | — | command, `docs catalog run` | `no-change` | conventions document; it names the commit kind only, which still holds |
| 2 | `.claude/context/devscene-flow-host.md` → `## Errors` | — | command, `docs catalog run` | `no-change` | conventions document; both rows still start again at every launch |
| 3 | `cli/README.md` (the paragraph listing the flow graphs) | — | command, `docs_catalog_documents` | `change` | Task 3 |
| 4 | `cli/templates/scripts/README.md` (**The other family in this directory is not generated.**) | — | command, `docs_catalog_documents` | `change` | Task 3 |
| 5 | `cli/templates/scripts/flows/docs_catalog_documents.graph.json` → `description` | template; the `scripts/flows/` copy is re-rendered after the merge | command, `docs catalog run` | `change` | Task 3 |
| 6 | `cli/templates/scripts/flows/docs_catalog_setup.graph.json` → `description` | template; the `scripts/flows/` copy is unaffected | command, `docs catalog run` | `no-change` | describes the start alone, which does not change |
| 7 | `cli/templates/state-dir/docs_catalog/README.md` (the **checklist** sentences) | — | command, `docs catalog run` | `change` | Task 3 |
| 8 | `devscene-flow-host/README.md` (every passage Task 14 names) | — | command, `NEXT_CHECKLIST` | `change` | Task 14 |
| 9 | `docs/cli.md` (the write-protected scripts) | — | command, `endOfRunChecks` | `no-change` | states which scripts are protected, not which runs apply them |
| 10 | `docs/config.md` → `execution.scriptDrivenPlanning`, `endOfRunChecks` and the paragraph below the table | — | command, `endOfRunChecks` | `change` | Task 17 |
| 11 | `docs/development.md` (gate legs `3g` and `3h`; the headless leg) | — | command, `docs_catalog_documents` | `change` | Task 16, for the graph's description alone where it leaves the `INDEX` out |
| 12 | `docs/flow-graph-walker.md` → `### The start of a docs catalog run`, `### A docs catalog run's documents` | — | command, `next: checklist` | `change` | Task 16 |
| 13 | `docs/instruction-files.md` → `### The docs-catalog loop` | — | command, `THE RUN DRIVER STARTED THIS DOCS RUN` | `change` | Task 16 |
| 14 | `docs/remote-execution.md` (script-driven planning in a job) | — | command, `docs catalog run` | `change` | Task 15 |
| 15 | `docs/watcher.md` (every passage Task 15 names) | — | command, `next: checklist` | `change` | Task 15 |
| 16 | `plugin/commands/branch-start-docs-autonomous.md` (**A docs run the run driver started — after step 3.**) | — | command, `THE RUN DRIVER STARTED THIS DOCS RUN` | `change` | Task 5 |
| 17 | `plugin/commands/branch-status.md` (the `unfinished` bullet) | — | command, `docs run` | `change` | Task 5 |
| 18 | `plugin/docs/AUTONOMOUS_FLOW.md` (the documentation entry point's row) | — | command, `docs_catalog_documents` | `change` | Task 5 |
| 19 | `plugin/instructions/prompt_injection_screen.md` (the docs engine's halt route and record) | — | command, `docs engine` | `no-change` | the screen does not change |
| 20 | `schemas/README.md` (the list of validated graphs) | — | command, `docs_catalog_documents` | `change` | Task 16, for the graph's description alone where it leaves the `INDEX` out |
| 21 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning`, `endOfRunChecks` | — | command, `endOfRunChecks` | `change` | Task 17 |
| 22 | `schemas/negative/README.md` | — | command, `endOfRunChecks` | `no-change` | states what each fixture proves about the key's shape |
| 23 | `schemas/negative/end-of-run-check-script-outside-repository.json` | — | command, `endOfRunChecks` | `no-change` | a fixture, not a description |
| 24 | `schemas/negative/end-of-run-check-without-fix.json` | — | command, `endOfRunChecks` | `no-change` | a fixture, not a description |
