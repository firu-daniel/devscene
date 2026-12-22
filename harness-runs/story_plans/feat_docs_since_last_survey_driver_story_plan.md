# Story: The run driver's docs phase after another run's survey

## Context

The run driver's docs phase surveys the whole branch only. When the committed target list holds another run's section, it hands the run to the engine session at the docs entry. This branch makes the driver do that work itself: it surveys what changed since the branch's last docs survey, takes over the targets earlier runs left open, writes them, and goes on to the closing steps with no engine session.

Constraints that bind the whole story:

- `plugin/instructions/docs_phase_instructions.md` is the reference for the range, the targets taken over and the literals. The driver matches it and the file does not change.
- The new rules take the run they work for as a parameter, because a user-review round will use them in a later branch. Only the task run is wired here.
- `HEAD`'s list is the only source for earlier sections. An uncommitted change to one is not trusted, so no half-made edit loses a target or lists it open twice.
- The docs phase stays best-effort: no failure blocks or parks the run.
- A committed list that cannot be read, and a docs phase found off, still go to the engine session.
- The graph `task_docs_survey` keeps its nodes, outcomes and text: the new cases use outcomes it already has.

The prompt's line that the run summary's docs line counts the targets taken over is read as: they are included in its written, skipped and open counts. They join this run's section, which the summary already reads, so that part is a test and not a new wording.

**Ship order.** The flow-host tasks come first and the documentation tasks of the `cli` and `plugin` layers after them, against the configured layer order, because each documents behaviour that must already be on the branch. The catch-all layer stays last.

**Top risks:** The driver's range could drift from the engine session's, which Task 1 guards by comparing both commands with the instructions. A stop between the edit and its commit could lose a target or list it twice; Task 6 rebuilds the list from `HEAD` and Task 8 proves it through whole drives. A documentation index carried over on its own would reach a dispatch that has no written document to fold in and fault the run; Task 4 writes it as an ordinary document.

## Phase 2 Readiness — Ordered Fix List

**This list is the single source of truth for the implementation loop.** Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_docs_since_last_survey_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Read the range since the last docs survey _(layer: devscene-flow-host)_ _(points: 15)_
2. [x] **Task 2** — Read the survey sections that stand before a run's own _(layer: devscene-flow-host)_ _(points: 10)_
3. [x] **Task 3** — Move open targets into a run's section and tell which were taken over _(layer: devscene-flow-host)_ _(points: 20)_
4. [x] **Task 4** — Give each document the range its target needs _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 5** — Take over open targets in the edit that writes the survey's section _(layer: devscene-flow-host)_ _(points: 10)_
6. [x] **Task 6** — Survey after another run's section and continue a section that follows one _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Prove whole drives over a list with another run's section _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Prove failed and interrupted drives over such a list _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Document the docs row's new cases in the flow host's README _(layer: devscene-flow-host)_ _(points: 8)_
10. [ ] **Task 10** — Prove the run summary counts targets taken over _(layer: devscene-run-report)_ _(points: 5)_
11. [ ] **Task 11** — Correct the docs catalog README adopters receive _(layer: cli)_ _(points: 5)_
12. [ ] **Task 12** — Correct when the driver leaves the docs entry open in the flow document _(layer: plugin)_ _(points: 5)_
13. [ ] **Task 13** — Record the decision and correct the configuration and watcher documents _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The documentation says what the driver does with a list that holds another run's section, and when it still leaves the docs entry to the engine session."*

**Derivation entry — corpus files (command).** Run from the repository root:

```
git grep -lE "another run's section|OTHER_RUN_LINE|FOLLOWS_LINE|does not come before" -- "*.md" "*.json" ":(exclude)harness-runs"
```

**Derivation entry — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states what the docs phase does with a target list.

**Closure invariant:** every site either entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `devscene-flow-host/README.md` → the `host` module list ("It hands off with `Dd` open when") and **The phase table.** ("leaving `Dd` open, `next: Dd`") | — | command entry, `another run's section` | `change` | Task 9 |
| 2 | `cli/templates/state-dir/docs_catalog/README.md` ("and for a list holding another run's section") | — | command entry, `another run's section` | `change` | Task 11 |
| 3 | `plugin/docs/AUTONOMOUS_FLOW.md` ("in three cases only") | — | command entry, `another run's section`, `does not come before` | `change` | Task 12 |
| 4 | `docs/config.md` → `execution.scriptDrivenPlanning` ("only when the docs phase left it open") | — | command entry, `another run's section` | `change` | Task 13 |
| 5 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` description ("only when the docs row left it open") | — | command entry, `another run's section` | `change` | Task 13 |
| 6 | `docs/watcher.md` → **The sequence: the driver, then the engine session** ("When the docs-survey row leaves `Dd` open") | — | command entry, `another run's section` | `change` | Task 13 |
| 7 | `docs/flow-graph-walker.md` → the two `### Phase D — the docs …` sections | — | command entry, `OTHER_RUN_LINE`, `FOLLOWS_LINE` | `change` | Task 13: a new dated section supersedes both statements, which stay as the record of what was decided then |
| 8 | `plugin/instructions/docs_phase_instructions.md` → `### Entering the phase` ("Never take another run's section as this run's list") | — | command entry, `another run's section` | `no-change` | the engine session's rules, which the task prompt excludes; the driver follows them |
