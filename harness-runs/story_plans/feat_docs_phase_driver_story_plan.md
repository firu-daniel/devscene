# Story: The run driver writes, reviews and commits the documents

## Context

With the docs phase on, the run driver today surveys the branch, commits a list of documents to write, and hands off. An engine session then writes the documents and runs every closing step after them. This branch moves that work to the driver, so a task run with the docs phase on finishes without an engine session for it.

The driver's docs row keeps its place, its ledger entry and its graph. The graph grows: after the list is committed, the walk takes the first open target, has it written and reviewed, commits it with its tick, and repeats until none is open. It then updates the documentation index where one exists, and ticks the docs entry.

These constraints hold everywhere:

- **Best-effort.** No failure to write, review or commit a document blocks or parks the run. A target that cannot be written or committed is closed in the list with its cause and never tried again.
- **Disk decides.** Every step is chosen from the list, the branch's last commit and a small progress record, so a stopped run goes on where it was. The record carries a digest of the document, so a lost or stale one costs at most one document written again.
- **Nothing skipped lands later.** A skipped new document is deleted and a skipped update restored, because a later fix run in the same working copy commits every changed file.
- **One list format, one set of prompts.** The driver and the engine session write the same list and use the same dispatch texts.
- **The engine session is unchanged.** It still runs its own docs phase with the driver off and in a user-review fix run.

One case stays with the engine session: a list with another run's section, where this run has none or comes after it. The documents then cover only what changed since the earlier survey, and those rules move to the driver with the user-review fix run.

The tasks follow the configured layer order, with the catch-all layer last.

**Top risks:** An interrupted drive could commit a half-written document or write a finished one twice, which Task 10 decides from disk and Task 13 checks at every stopping point. A skipped document could slip into a later commit, which Task 8 prevents and Task 14 tests with a commit of everything left in the working copy. A failure that changes nothing on disk could make the walk repeat for ever, so Task 11 ends the phase when the list itself cannot be written.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below from top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as the sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves to `harness-runs/task_plans/feat_docs_phase_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Let the commit wrapper commit a document with its tick and records _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Extend the docs-survey graph to write, review and commit each document _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Give the docs phase one dispatch block per agent call _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — State who ticks the docs entry when the driver writes the documents _(layer: plugin)_ _(points: 8)_
5. [x] **Task 5** — Read each target of the list and the range its documents cover _(layer: devscene-flow-host)_ _(points: 15)_
6. [x] **Task 6** — Tick, skip and add entries in the target list's text _(layer: devscene-flow-host)_ _(points: 15)_
7. [ ] **Task 7** — Keep the progress of the document being written _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Put a skipped document back and record what a person must read _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Dispatch the writer and the reviewer and keep what they answer _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Choose the next step of the docs phase from what is on disk _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Commit each document, close a skipped one and finish the list _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Run the whole docs phase as the driver's docs row _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Test the docs phase through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Test the docs phase's failures through whole drives _(layer: devscene-flow-host)_ _(points: 15)_
15. [ ] **Task 15** — Describe the driver's docs phase in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [ ] **Task 16** — Prove the run summary's docs line for a list the driver worked through _(layer: devscene-run-report)_ _(points: 8)_
17. [ ] **Task 17** — Carry the wrapper and the graph into this repository's own scripts _(layer: general)_ _(points: 8)_
18. [ ] **Task 18** — Record the driver's docs phase in the developer documents _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"With the docs phase on and documents to write, the driver writes and reviews each target, updates the documentation index where one exists, ticks the docs entry and goes on to finish the run with no engine session."*

**Derivation entry — documents that describe the driver's docs row (command).** `git grep -lE "docs survey|docs-survey|docs_survey" -- '*.md' '*.txt' 'schemas/*.json' ':!harness-runs' ':!examples'`

**Derivation entry — documents that name the list's commit or the needs-review register (command).** `git grep -lE "docs-targets|docs_targets|DOCS_TARGETS|needs_review\.md" -- '*.md' '*.txt' ':!harness-runs' ':!examples'`

**Derivation entry — documents that state how a document is written or reviewed after a change (command).** `git grep -lE "mode: update" -- '*.md' '*.txt' ':!harness-runs' ':!examples'`

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` (**The run driver.**, **The phase table.**, **Check 11.**, **Check 14.**, the files a drive writes) | — | first and second entries | `change` | Task 15 |
| 2 | `docs/config.md` (`execution.scriptDrivenPlanning`) | — | first entry, "docs survey and its target list" | `change` | Task 18 |
| 3 | `docs/development.md` (legs `3g` and `3h`) | — | first entry, the docs-survey graph | `no-change` | it lists the validated graph files, and this graph keeps its name and place |
| 4 | `docs/flow-graph-walker.md` (`### Phase D — the docs survey row`) | — | first and second entries | `change` | Task 18 |
| 5 | `docs/instruction-files.md` (`### The docs target list`) | — | first and second entries | `change` | Task 18 |
| 6 | `docs/watcher.md` (**The sequence**) | — | first entry | `change` | Task 18 |
| 7 | `plugin/docs/AUTONOMOUS_FLOW.md` (**Routing of the planning loop**, **6. The closing phase**) | — | first entry | `change` | Task 4 |
| 8 | `plugin/instructions/autonomous_pause_and_ledger.md` (`### 1.5 Who flips`) | — | first entry, "its docs survey left" | `change` | Task 4 |
| 9 | `schemas/devscene.config.schema.json` (`execution.scriptDrivenPlanning`) | — | first entry | `change` | Task 17 |
| 10 | `cli/templates/state-dir/docs_catalog/README.md` | — | second entry, `needs_review.md` | `change` | Task 2 |
| 11 | `plugin/instructions/docs_phase_instructions.md` (`## Loop`) | — | second and third entries | `change` | Task 3 |
| 12 | `plugin/agents/docs-writer.md` (**Write / update**) | — | third entry | `change` | Task 3 |
| 13 | `plugin/agents/docs-reviewer.md` (**Update (`mode: update`)**) | — | third entry | `change` | Task 3 |
| 14 | `.claude/context/conventions.md` (`## Commit-message policy`) | — | second entry, its provenance line | `no-change` | a conventions document; the policy lacks the new document subject, recorded in `corpus_staleness` |
| 15 | `plugin/instructions/untrusted_input.md` (`## Where a report goes`) | — | second entry, the `docs-writer` row | `no-change` | it tells the agent where its report goes, which stays its `notes` |
| 16 | `plugin/instructions/docs_orchestration_instructions_autonomous.md` | — | second entry | `no-change` | the docs catalog run, which the task prompt excludes |
| 17 | `docs/run-phases-graph-research/04-orchestrator-judgement.md` | — | second entry | `no-change` | a dated research record |
| 18 | `docs/run-phases-graph-research/reviews/04-orchestrator-judgement.md` | — | second entry | `no-change` | a review of row 17's record |
| 19 | `docs/run-state-record-research/05-artifacts-off-default-branch.md` | — | second entry | `no-change` | a dated research record |
| 20 | `docs/work-report-research/docs-writer.md` | — | second and third entries | `no-change` | a dated research record |
| 21 | `docs/work-report-research/reviews/docs-writer.md` | — | second entry | `no-change` | a review of row 20's record |
