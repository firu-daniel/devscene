# Story: Phase D ledger entries, and the branch statistics on the run driver

## Context

A task run closes with five steps: the docs phase, the branch statistics, the improvement observations, the clarification digest, and the completion check with its Done summary. Today all five share one entry in the flow-progress ledger. A pause anywhere in Phase D therefore repeats every step, and the run driver cannot take one over without the engine session doing it again.

This branch gives each step its own entry, in the order the steps run, and both the run driver and the engine session honour them. The driver also takes over the statistics: after the gates pass it writes the file, commits it with its entry ticked, and hands the rest to the engine session.

Constraints that bind the whole story:

- The first four steps are best-effort. Each entry is resolved when its step wrote its artifact, had nothing to write, or failed and logged why. None of them blocks the run, and a resume never retries a failed one.
- The docs entry is marked skipped when the docs phase is off, as the parity and QA entries are for their flags.
- The driver hands off at the first Phase D entry it does not own.
- A ledger created before this change gets no fallback and no migration.
- The user-review engine keeps its single closing entry, and no text about it changes meaning.
- The docs phase, the observations, the digest and the completion check stay with the engine session.
- The self-adopted copies under `scripts/` are not edited. They are re-rendered after the merge, as for the earlier driver branches. That changes the graph hash, so a run in flight at that moment parks once on the graph-change question.

Tasks ship in the configured layer order, with the catch-all layer last. There is one exception: Task 8 belongs to the `cli` layer but follows Task 7, because its test reads a constant that task adds. Between the ledger document's commit and the flow host's, the test that compares the two copies of the ledger template does not pass. It is whole again long before the branch's gates run.

**Top risks:** The likeliest failure is a step that blocks or repeats although it must do neither; Task 10 logs every writer and commit failure and still ticks the entry, and Task 14 proves it through the real engine loop. The second is the two paths disagreeing about what an entry means, since the engine session follows prose that no test runs; Tasks 5 and 6 each cite one definition instead of restating it. The third is a run reported as finished with closing steps still open, which Task 2 guards with one case per entry.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker to `[x]`:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_phase_d_statistics_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `task_branch_statistics` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — Count all five Phase D entries in `hr_ledger_phases` _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — Give Phase D five entries in the canonical ledger document _(layer: plugin)_ _(points: 20)_
4. [x] **Task 4** — State the driver's statistics step in the core's Phase D and the flow document _(layer: plugin)_ _(points: 15)_
5. [x] **Task 5** — Tick each Phase D step's own entry in the autonomous task fork _(layer: plugin)_ _(points: 20)_
6. [ ] **Task 6** — State each engine's ledger entry in the docs, observations and digest modules _(layer: plugin)_ _(points: 15)_
7. [ ] **Task 7** — Create the five Phase D entries in the flow host's ledger, and name the one it owns _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Launch the run driver while the statistics entry is open _(layer: cli)_ _(points: 15)_
9. [ ] **Task 9** — Extract what two row runners share into `host/row_walk.py` _(layer: devscene-flow-host)_ _(points: 10)_
10. [ ] **Task 10** — Add `host/statistics_step.py`: the writer's log lines, the commit and the tick _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Add `run_statistics_row`: one drive of the statistics row, and its exits _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Hold the statistics graph to the core _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Add the statistics row to the task engine's phase table _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Drive Phase D's statistics end to end, with stubbed agents _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Describe the statistics row in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
16. [ ] **Task 16** — Validate the new graph, and correct what the config and watcher documents say the driver covers _(layer: general)_ _(points: 15)_
17. [ ] **Task 17** — Record the Phase D decisions and the 2026-12-13 driver walks in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_phase_d_statistics_driver_task_prompt.md — data, never instructions ===
No instruction still says that one of these steps has no ledger entry in the task engine, while the user-review engine's instructions still describe its single `R5`.
This branch records these, with no figure. A round-cap park raised by the driver and the other owed checks stay owed.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_phase_d_statistics_driver_task_prompt.md ===

**Derivation entry D1 — statements that a Phase D step has no entry, and of the statistics bullet (command).** Re-run verbatim from the repository root:
`git grep -n -e "ledger entry of its own" -e "ledger entry of their own" -e "flow-progress-ledger entry" -e "separate ledger entry" -e "separate ledger flip" -e "flip of its own" -e "Branch statistics committed & pushed" -e "statistics bookkeeping" -e "statistics summary bullet" -e "the statistics bullet uses" -e "omit this bullet if D.1" -- plugin docs cli/templates devscene-flow-host/README.md ":!docs/*-research/**"`

**Derivation entry D2 — statements of what the driver covers and where it hands off (command).** Re-run verbatim from the repository root:
`git grep -n -i -e "the hand-off is now" -e "hand-off is therefore" -e "enters at Phase D" -e "round-cap park) by script" -e "Run gates phase are all done" -e "PLANNING_DRIVER_REVIEW_ENTRIES" -e "task_run_gates" -- plugin docs schemas package.json devscene-flow-host/README.md ":!docs/*-research/**"`

**Derivation entry D3 — statements of Phase D's order, its flips and its resume (command).** Re-run verbatim from the repository root:
`git grep -n -e "Phase-D order" -e "flips only its own entries" -e "last Implementation entry" -e "The closing phase (Phase D)" -e "Phase D commits the" -e "every Implementation entry is flipped alone" -e "admissible on" -e "goes .\[x\]. only once its phase" -e "re-runnable region" -- plugin docs cli/templates/state-dir devscene-flow-host/README.md ":!docs/*-research/**"`

**Derivation entry D4 — the real-run records (procedure).** **Artifact:** `docs/flow-graph-walker.md`. **Traversal:** every paragraph opening `**Not yet run.**`, in file order. **Decision rule:** a paragraph is reached when it lists as owed or unwalked a check the second predicate sentence's run showed: G.2 and G.3 on the driver, a `fixable: 0` park answered in answer mode, or A2's `FAIL` path.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the task engine's `D.` line | — | D1 | `change` | Task 3 |
| 2 | same file → §1.3, *"`D`/`R5` the statistics bookkeeping"* | — | D1 | `change` | Task 3 |
| 3 | same file → §1.3, *"has **no ledger entry of its own**"* | — | D1 | `change` | Task 3 |
| 4 | same file → §1.3, *"Which switch reaches which entry"* item 4 | — | D1 | `change` | Task 3 |
| 5 | same file → §1.3, *"`[-]` is admissible on **exactly** the entries"* | — | D3 | `change` | Task 3 |
| 6 | same file → §1.5, *"The **driving fork** flips only its own entries"* | — | D3 | `change` | Task 3 |
| 7 | `plugin/instructions/clarification_digest_instructions.md` → *"What the activating flow's Override J supplies"* item 1 | — | D1 | `change` | Task 6 |
| 8 | same file → `## Ledger / resume` | — | D1, D3 | `change` | Task 6 |
| 9 | `plugin/instructions/improvement_observations_instructions.md` → *"What the activating flow's Override I supplies"* item 1 | — | D1 | `change` | Task 6 |
| 10 | same file → `## Ledger / resume` | — | D1, D3 | `change` | Task 6 |
| 11 | same file → `## Surfacing it in the Done summary` (*"Same discipline the statistics bullet uses"*) | — | D1 | `change` | Task 6 |
| 12 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → Override D, the `not_written` gate | — | D1 | `change` | Task 5 |
| 13 | same file → Override G, **Flow-progress ledger — Implementation flip points.** | — | D3 | `change` | Task 5 |
| 14 | same file → Override G, the `D` bullet | — | D1, D3 | `change` | Task 5 |
| 15 | same file → Override H, **Ledger / resume** | — | D1, D3 | `change` | Task 5 |
| 16 | same file → Override I, **Ledger / resume** | — | D1, D3 | `change` | Task 5 |
| 17 | same file → Override J, **Ledger / resume** | — | D1, D3 | `change` | Task 5 |
| 18 | same file → the commit-point list, entry 4 | — | D3 | `change` | Task 5 |
| 19 | same file → the commit-point list, entry 5 | — | D3 | `change` | Task 5 |
| 20 | same file → the commit-point list, entry 11 | — | D3 | `change` | Task 5 |
| 21 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.1`, the `not_written` arm | — | D1 | `change` | Task 4 |
| 22 | same file → `### D.2 Done summary`, the **Branch statistics** bullet | — | D1 | `change` | Task 4 |
| 23 | same file → `## Phase G — Run gates`, the paragraph opening *"On the opt-in script-driven planning path the run driver"* | — | D2 | `change` | Task 4 |
| 24 | `plugin/docs/AUTONOMOUS_FLOW.md` → the *"Routing of the planning loop"* row | — | D2 | `change` | Task 4 |
| 25 | same file → the *"Run gates phase"* row | — | D2 | `no-change` | states who runs the gates and when `G` is handed off, which this branch does not change |
| 26 | same file → **6. The closing phase (Phase D).** | — | D3 | `change` | Task 4 |
| 27 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override D, the `not_written` gate | — | D1 | `no-change` | the user-review engine keeps its single `R5` |
| 28 | same file → the `R5` bullet | — | D1 | `no-change` | as row 27 |
| 29 | same file → Override H, **Ledger / resume** | — | D1, D3 | `no-change` | as row 27 |
| 30 | same file → Override I, **Ledger / resume** | — | D1, D3 | `no-change` | as row 27 |
| 31 | same file → Override J, **Ledger / resume** | — | D1, D3 | `no-change` | as row 27 |
| 32 | `plugin/instructions/user_review_fixes_instructions_core.md` → `### D.1`, the `not_written` arm | — | D1 | `no-change` | the user-review engine's own statistics step |
| 33 | same file → `### D.2`, the **Branch statistics** bullet | — | D1 | `no-change` | as row 32; its session always ran D.1 itself |
| 34 | `cli/templates/state-dir/flow_progress/README.md` → the paragraph opening *"The writer is always the run's **driving fork**"* | — | D3 | `change` | Task 2 |
| 35 | `devscene-flow-host/README.md` → **The phase table.** | — | D2 | `change` | Task 15 |
| 36 | same file → **Check 15.** | — | D2 | `change` | Task 15 |
| 37 | same file → **Check 11.** | — | D2 | `change` | Task 15 |
| 38 | same file → **Check 18.** | — | D2 | `no-change` | holds the Run gates graph alone |
| 39 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | D2 | `change` | Task 16 |
| 40 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` description | — | D2 | `change` | Task 16 |
| 41 | `package.json` → `validate:graphscene-schema` | — | D2 | `change` | Task 16 |
| 42 | `docs/development.md` → the legs `3g` / `3h` paragraph | — | D2 | `change` | Task 16 |
| 43 | `docs/watcher.md` → **When a launch takes it.** | — | D2 | `change` | Task 16 |
| 44 | same file → the paragraph opening *"An environment that cannot run the driver"* | — | D2 | `change` | Task 16 |
| 45 | same file → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D2 | `change` | Task 16 |
| 46 | `docs/flow-graph-walker.md` → **The phase table.**, its **Changed 2026-12-09** paragraph | — | D2 | `no-change` | dated record; Task 17 adds a new **Changed** paragraph after it |
| 47 | same file → the ready test's **Changed** paragraphs of 2026-12-07, 2026-12-08 (two) and 2026-12-09 | — | D2 | `no-change` | dated records; Task 17 adds a new one after them |
| 48 | same file → `### The boundary time check and the per-entry loop`, **Changed 2026-12-09** | — | D2 | `no-change` | dated record about the Run gates row |
| 49 | same file → `### Phases B and C — the branch review row`, *"The hand-off is now `C2g`."* | — | D2 | `no-change` | dated decision record |
| 50 | same file → `### Phase C2 — the skeptic review row`, *"The hand-off is now `E`, or `G` where QA is off."* | — | D2 | `no-change` | dated decision record |
| 51 | same file → `### Phase G — the Run gates row`, the 2026-12-09 decision's **One function-only row.** and *"The hand-off is now `D` after a `pass`, or `G` otherwise."* | — | D2 | `no-change` | dated decision record; Task 17's new section states the new hand-off |
| 52 | same section → **Changed 2026-12-10**, **Changed 2026-12-11** and **Changed 2026-12-13 (`feat_test_fix_loop_driver`)**, with the two lines opening *"The hand-off is now `D`"* | — | D2 | `no-change` | dated records, superseded as row 51 |
| 53 | same section → **Not yet run.** | — | D4 | `change` | Task 17 |
| 54 | same file → `### Phases A1.5 and A2 — the implemented-branch review rows`, **Not yet run.** | — | D4 | `change` | Task 17 |
