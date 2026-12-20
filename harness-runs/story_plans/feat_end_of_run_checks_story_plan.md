# Story: Apply the configured end-of-run checks before a run finishes

## Context

A repository can already list `endOfRunChecks` in `devscene.config.json`: each entry names a check script and the script that fixes what it finds. Nothing runs them. This story makes the run driver, `devscene-run-driver`, run them as the last thing a task-engine drive does, and park the run when a check cannot be made to pass.

The step sits outside the phase table on purpose. The driver commits its observations file and its run reports record after the last table row has ended, so a row would miss both files. The step therefore runs in the command, after those commits, and only when the drive is about to hand off `done`. At that point every ledger entry is already ticked, so the ledger cannot say that the checks are still owed. The watcher has to learn it another way: today it sends a relaunch over a finished ledger to an engine session, which would finish the run unchecked.

Constraints that bind the whole story:

- The check list, the checks and the fixes come from the main checkout, never from the run's working copy. They run outside the sandbox, with the working copy as their working directory.
- A check covers the whole tree. A failure is fixed or the run parks; it is never only reported.
- No agent is dispatched.
- A repository with no check configured behaves exactly as it does today.
- A run that an engine session finishes does not get the step. User-review fix runs, docs catalog runs and the watcher's own run analytics commit are out of scope.

The tasks ship in the configured layer order, catch-all last. The self-adopted copies under `scripts/` belong to the catch-all layer, so they follow their templates at the end.

**Top risks:** a drive killed between a fix and its commit leaves a tree that passes its check while the branch still holds the bad file, so Task 4 records the tree before the first fix and Task 5 commits by that record, not by the check's answer. A relaunch over a finished ledger could skip the checks and be reported as completed, which Task 2 closes in the watcher. Unsandboxed code could be steered by the working copy's git configuration, which Task 3 avoids by reading the tree with no filter driver and no file-system monitor.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_end_of_run_checks/task_<K>_plan.md`.

1. [x] **Task 1** — Add the `end-of-run-fixes` artifact kind to the commit wrapper _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Relaunch the run driver over a finished ledger when checks are configured _(layer: cli)_ _(points: 20)_
3. [x] **Task 3** — Read the configured checks and the working copy's uncommitted changes _(layer: devscene-flow-host)_ _(points: 15)_
4. [x] **Task 4** — Run one check or fix script, and keep the record of the tree before a fix _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Build the end-of-run step: check, fix, commit or park _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 6** — Run the step at the end of a drive and prove it through whole drives _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — Document when a run applies the checks, in the schema and `docs/config.md` _(layer: general)_ _(points: 10)_
8. [x] **Task 8** — Update this repository's own script copies and the driver's documents _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The setting's documentation says when a run applies the checks."*

**Derivation entry A — text about the setting (command).** `git grep -nE "No run applies|no run applies|endOfRunChecks" -- docs schemas plugin cli/src cli/templates devscene-flow-host/README.md README.md ARCHITECTURE.md CONTRIBUTING.md .claude`

**Derivation entry B — text about when the driver is taken, which this story changes (command).** `git grep -nE "PLANNING_DRIVER_REVIEW_ENTRIES|none is pending" -- docs plugin devscene-flow-host/README.md README.md ARCHITECTURE.md .claude`

**Derivation entry C — text listing the artifact kinds that take `--path`, or the fixed commit subjects (command).** `git grep -nE "rescreened-input|Record docs targets for" -- docs plugin devscene-flow-host/README.md .claude ":!docs/*-research/*"` The research directories are left out because they are dated records.

**Derivation entry D — documents that describe the drive's end (procedure).** Artifact: `docs/watcher.md`, `docs/flow-graph-walker.md`, `docs/config.md` and `devscene-flow-host/README.md`. Traversal: each line holding `next: done`, `hands off `, `run-complete step` or `drive-end`, in file order. Decision rule: a line is a candidate when a reader would conclude from it that a drive ends with the run-complete row, or that `next: done` follows it directly.

**Derivation entry E — text about how a stop over a finished ledger is recorded (command).** `git grep -nE "ledger finished|finished ledger|park, pause or ledger" -- docs plugin README.md ARCHITECTURE.md devscene-flow-host/README.md .claude ":!docs/*-research/*"` The research directories are left out for the same reason.

**Standing artifacts.** No matrix under `harness-runs/` covers these files, so no entry is owed for that row class.

**Closure invariant:** every site each entry reaches appears as a row below. A source-code hit, comments included, is not a corpus site; the rows group a file's hits when one disposition holds for all of them.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/config.md` → §5, the `endOfRunChecks` row | — | A, "No run applies these checks in this release" | `change` | Task 7 |
| 2 | `docs/config.md` → **What an `endOfRunChecks` entry's scripts must do.** | — | A, "No run applies these checks in this release" | `change` | Task 7 |
| 3 | `schemas/devscene.config.schema.json` → `endOfRunChecks.description` | — | A, "No run applies them in this release" | `change` | Task 7 |
| 4 | `docs/config.md` → §5, the `execution.scriptDrivenPlanning` row | — | D, lists what the driver runs through the run-complete step | `change` | Task 7 |
| 5 | `docs/cli.md` → **Everything that runs outside the sandbox is write-protected on both sides** | — | A, `endOfRunChecks` | `no-change` | states which scripts are protected and why, which stays true |
| 6 | `docs/remote-execution.md` → **The step.** of the job-surface refusal | — | A, `endOfRunChecks` | `no-change` | states what a branch may not change, which stays true |
| 7 | `schemas/negative/README.md` and the two `schemas/negative/end-of-run-check-*.json` fixtures | — | A, `endOfRunChecks` | `no-change` | each isolates a shape the schema refuses; the shape does not change |
| 8 | `docs/watcher.md` → **When a launch takes it.** and the off-reason paragraph after it | — | B | `change` | Task 8 |
| 9 | `docs/watcher.md` → **The sequence: the driver, then the engine session** | — | D, `next: done` | `change` | Task 8 |
| 10 | `docs/watcher.md` → the `commit-on-branch.sh` row | — | C, "Three artifact kinds take paths" | `change` | Task 8 |
| 11 | `docs/flow-graph-walker.md` → the dated **Changed** paragraphs on the ready test, and its earlier hand-off records | — | B and D | `no-change` | each is a dated record of what one branch changed; Task 8 adds a new dated record instead |
| 12 | `docs/flow-graph-walker.md` → end of the Phase D records | — | D | `change` | Task 8 adds the record of this decision |
| 13 | `devscene-flow-host/README.md` → **The run driver.** and the `devscene-run-driver` argument and exit tables | — | D | `change` | Task 6 |
| 14 | `devscene-flow-host/README.md` → the `rescreened-input` mention in **The run driver.** | — | C | `no-change` | describes the setup row's own commit, which does not change |
| 15 | `plugin/instructions/prompt_injection_screen.md` → the `rescreened-input` command | — | C | `no-change` | one kind's own call, unaffected by a new kind |
| 16 | `.claude/context/conventions.md` → the fixed-form subject list | — | C, "Record docs targets for" | `no-change` | a conventions document is never a plan target; the missing subject is raised as a stale rule for a supervised follow-up |
| 17 | `docs/watcher.md` → §1 step 7, the `completed` and `paused` rows of the state table, and the driver's exit `3` row | — | E | `change` | Task 8 |
| 18 | `docs/watcher.md` → **A zero exit over an unfinished ledger is a pause, not a completion.** | — | E | `no-change` | describes a session that ended before its ledger did, which stays true |
| 19 | `docs/remote-execution.md` → the bounded automatic resume decision, and **The pause note belongs to the run that wrote it.** | — | E | `no-change` | describe what follows an `unfinished` pause, which is the same for the new case |
| 20 | `docs/instruction-files.md` → the user-review engine's round comparison | — | E, "finished ledger" | `no-change` | about a previous round's ledger, not about how a stop is recorded |
| 21 | `plugin/commands/branch-status.md` → the wording for an `unfinished` pause | — | E | `no-change` | the way on it gives, a resume, is right for the new case, and the watcher's notification names the cause |
| 22 | `devscene-flow-host/README.md` → the watcher's launch paragraph, after the `devscene-run-driver` exit table | — | E, "park, pause or ledger" | `no-change` | says where the watcher classifies a stop from; `docs/watcher.md` owns which state results |
