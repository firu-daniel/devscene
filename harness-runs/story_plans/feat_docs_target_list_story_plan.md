# Story: The docs phase's committed target list

## Context

The docs phase of the two autonomous code flows surveys the branch's diff into documentation targets and writes one document per target. The targets live only in the session that ran the survey, so a paused or crashed phase starts over. This story puts them in a committed file, `<state_dir>/docs_catalog/<branch>_doc_targets.md`, which the phase writes after the survey, ticks with each document, and reads first on every entry.

The file holds one section per survey, newest last, headed by the run that made it. The section records the commit surveyed, so a user-review round surveys only what the branch changed since then, and an earlier run's section never counts as the current run's list.

What binds the story:

- The phase stays best-effort: no failure in it blocks or parks a run.
- Only the phase an engine session runs changes. The run driver still hands off at the docs entry, the docs catalog run is untouched, and the user-review ledger gains no docs entry.
- With `phases.docs` off nothing is written. It is off in this repository, so no run here exercises the phase.
- The list's format is a contract between prose an orchestrator follows and a Python reader for the run summary.

Tasks ship in the configured layer order, the catch-all last.

**Top risks:** The format could drift between the instruction file that writes it and the summary reader; Task 2 owns it and Task 5 restates it literally with tests on that text. A resume could rewrite a finished document or lose a tick when a session dies between the tick and the commit; Task 2's resume rules cover that window. The since-last-survey range could pull in work merged from the default branch or miss hand commits; Task 2 fixes the commands and has them probed.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_docs_target_list/task_<K>_plan.md`.

1. [x] **Task 1** — Add the `docs-targets` artifact kind and describe the target list in the state-dir templates _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — Record, tick and resume the docs phase from a committed target list _(layer: plugin)_ _(points: 20)_
3. [x] **Task 3** — Point the autonomous forks, the ledger module and the flow document at the target list _(layer: plugin)_ _(points: 10)_
4. [x] **Task 4** — Add the target list's path to the branch artifact names _(layer: devscene-flow-host)_ _(points: 5)_
5. [x] **Task 5** — Read the run summary's docs line from the target list _(layer: devscene-run-report)_ _(points: 20)_
6. [x] **Task 6** — Carry the artifact kind into the self-adopted scripts and record the list's readers _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"Make the docs phase record its documentation targets as a committed list on the branch, tick each target in the same commit as its document, and continue from that list when a run resumes."*

**Derivation entry — text about the docs phase or a phase's detail index (command).**

```
git grep -lE '[Dd]ocs phase|[Dd]ocumentation phase|docs_phase_instructions|detail index|detail checklist' -- plugin cli/templates/state-dir docs README.md ARCHITECTURE.md devscene-flow-host/README.md devscene-run-report/README.md harness-runs/README.md 'harness-runs/*/README.md' harness-runs/lessons.md .claude/context ':!docs/*research*'
```

**Derivation entry — text listing the fixed commit subjects (command).**

```
git grep -lF 'chore: Add run summary for' -- plugin cli/templates docs .claude/context ':!docs/*research*'
```

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/docs_phase_instructions.md` | — | entry 1 | `change` | Task 2 |
| 2 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override H`, the commit-point list | — | entry 1 | `change` | Task 3 |
| 3 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override H`, `### Override E` | — | entry 1 | `change` | Task 3 |
| 4 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.2` | — | entry 1 | `change` | Task 3 |
| 5 | `plugin/docs/AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).** | — | entry 1 | `change` | Task 3 |
| 6 | `cli/templates/state-dir/docs_catalog/README.md` | template | entry 1 | `change` | Task 1 |
| 7 | `cli/templates/state-dir/flow_progress/README.md` | template | entry 1 | `change` | Task 1 |
| 8 | `harness-runs/flow_progress/README.md` | self-adopted | entry 1 | `change` | Task 6 |
| 9 | `docs/instruction-files.md` | — | entry 1 | `change` | Task 6 |
| 10 | `plugin/agents/docs-writer.md` | — | entry 1 | `no-change` | its survey and update dispatch shapes and its return stay as they are |
| 11 | `plugin/agents/docs-reviewer.md` | — | entry 1 | `no-change` | its dispatch shape and `missed_docs` return stay as they are |
| 12 | `plugin/schemas/docs-writer.return.json` | — | entry 1 | `no-change` | no return field changes |
| 13 | `plugin/schemas/docs-reviewer.return.json` | — | entry 1 | `no-change` | no return field changes |
| 14 | `plugin/agents/conventions-reviewer.md` | — | entry 1 | `no-change` | names the docs phase only as the owner of prose outside code comments |
| 15 | `plugin/agents/conventions-writer.md` | — | entry 1 | `no-change` | same sentence as row 14 |
| 16 | `plugin/agents/layer-implementer.md` | — | entry 1 | `no-change` | same sentence as row 14 |
| 17 | `plugin/commands/analyze.md` | — | entry 1 | `no-change` | same sentence as row 14 |
| 18 | `plugin/commands/README.txt` | — | entry 1 | `no-change` | names the docs catalog command, out of scope |
| 19 | `plugin/commands/branch-start-plan-autonomous.md` | — | entry 1 | `no-change` | lists the docs phase as a fork delta and states nothing about its targets |
| 20 | `plugin/commands/branch-start-user-review-fix-autonomous.md` | — | entry 1 | `no-change` | same as row 19 |
| 21 | `README.md` | — | entry 1 | `no-change` | says the captured example runs no docs phase, still true |
| 22 | `devscene-flow-host/README.md` | — | entry 1 | `no-change` | states the hand-off at `Dd`, which this story keeps |
| 23 | `docs/flow-graph-walker.md` | — | entry 1 | `no-change` | states which rows the driver owns, unchanged here |
| 24 | `docs/cli.md` | — | entry 1 | `no-change` | describes the flags that turn the phase on |
| 25 | `docs/config.md` | — | entry 1 | `no-change` | describes the keys, whose meaning is unchanged |
| 26 | `docs/sandbox-record.md` | — | entry 1 | `no-change` | a record of commit trailers, still true |
| 27 | `cli/templates/scripts/lib/unit-commit-lib.sh` | template | entry 2 | `change` | Task 1; its copy `scripts/lib/unit-commit-lib.sh` is Task 6's |
| 28 | `.claude/context/conventions.md` → `## Commit-message policy` | — | entry 2 | `no-change` | conventions document: its fixed-subject list will lack `chore: Record docs targets for <branch>`, reported as a `stale-rule` for a supervised edit |
