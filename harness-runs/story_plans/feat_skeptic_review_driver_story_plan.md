# Story: Phase C2 — the skeptic review and its fixes — on the run driver

## Context

This branch moves Phase C2 onto the run driver. With `execution.scriptDrivenPlanning` on, after Phase C the driver walks one new row, `task_skeptic_review`, owning `C2g`, `C2m` and `C2f`: `skeptic-reviewer` reviews the fixed branch, `review-plan-reviewer` meta-reviews its index on `FAIL`, and the per-entry loop fixes the findings over unit-loop row `C2.4` with no per-unit review. A headless run then hands the engine session off at `E`, or `G` where QA is off. The row reuses what the branch review driver (#555) built: the meta-reviewed generator, commit-then-park and the answer route.

**What binds every task.**
- One graph, never two rows; one dispatch per node; the work and its tick land in one commit; the drive stops only at a clean boundary and runs no parallel set.
- A question-free `PASS` writes no file and goes past the meta-review and the fix loop, ticking `C2g`, `C2m`, then `C2f`.
- The tick order copies Phase B's: `--flip C2g` rides C2.3's commit after the meta `PASS`, then `C2m` is ticked alone.
- Every review question parks, ungraded, on `PASS` and `FAIL` alike. On `FAIL` the index is committed with C2.3's call and no tick, then pushed; on `PASS` nothing is committed. Either park opens `Phase C2 review questions` and carries `Review park: <skeptic_review_path>`.
- The answer goes back through `skeptic-reviewer`'s own contract, advancing no meta iteration; its return is read as C2.1's. It is consumed by the review's commit, or by the `C2g` flip on the `PASS` route.
- An answer's `PASS` over the committed index still reaches the meta-review, because those findings are still owed C2.2–C2.4. A `PASS` leaving an untracked index fails.
- Before a generating or answer dispatch, an index and findings folder git does not track are removed.
- Every new function node routes `error` and `landed_wrong` to `<ask>` resuming at itself.

**Ship order** is the configured layer order, with one exception: Task 5 (`cli`) ships after Task 4 (`devscene-flow-host`), because its test reads the ledger constant Task 4 names. The row joins `PHASE_TABLES` only after its graph, reader, row, agreement checks and end-to-end drive exist.

**After the merge**, re-rendering the self-adopted `scripts/` changes the graph hash, so every paused or in-flight run parks once on the graph-change question. This branch's own drive, and a first real skeptic `PASS` with questions, are recorded by hand later, never as a unit's evidence.

**Top risks:** the `PASS`-with-questions route has no index, so the pending rule never retires its answer; a pair could be re-dispatched or held at the top level for ever once `C2g` is `[x]`. Task 11 holds pairs only while the generating entry is open, and Task 13 drives the route end to end. Second, the skeptic's return read by `branch-reviewer`'s reader fails on every `PASS` and every `FAIL`; Task 6 parameterises one reader by the generator and reads `index_path` from the return document. Third, a core heading carrying two fenced blocks fails the prompt builder at construction; Task 2 leaves one under C2.1 and C2.2, and Task 9 holds it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below from top to bottom.

**Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating.

`[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only. The commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_skeptic_review_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `task_skeptic_review` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 15)_
2. [ ] **Task 2** — State Phase C2's driver path in the core and `AUTONOMOUS_FLOW.md`, one fenced block under C2.1 and C2.2 _(layer: plugin)_ _(points: 15)_
3. [ ] **Task 3** — Restate Override G's `C2g` / `C2m` bullet in Phase B's tick order _(layer: plugin)_ _(points: 10)_
4. [ ] **Task 4** — Name the skeptic review row's ledger entries _(layer: devscene-flow-host)_ _(points: 5)_
5. [ ] **Task 5** — Launch the run driver while `C2g`, `C2m` or `C2f` is pending _(layer: cli)_ _(points: 15)_
6. [ ] **Task 6** — One reader for a meta-reviewed generator's returns: `returned`, or `PASS` / `FAIL` with questions _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — The canonical block gains the clean-pass meta-reviewed generator; hold `task_skeptic_review.graph.json` to it _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Declare `SKEPTIC_REVIEW_ROW` for the `task_skeptic_review` flow _(layer: devscene-flow-host)_ _(points: 10)_
9. [ ] **Task 9** — Core agreement holds the skeptic review graph, its meta-review cap and its `PASS` question park _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Hold the skeptic row's park literals and prompts to the core and `skeptic-reviewer` _(layer: devscene-flow-host)_ _(points: 10)_
11. [ ] **Task 11** — Hold a review park's pairs only while its generating entry is open _(layer: devscene-flow-host)_ _(points: 10)_
12. [ ] **Task 12** — Remove an untracked review index before an answer re-dispatch too _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Drive the skeptic review row end to end along every route _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Add the skeptic review row to the task engine's `PHASE_TABLES` _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Bring `devscene-flow-host/README.md` up to the skeptic review row _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Validate the new graph and restate `execution.scriptDrivenPlanning` _(layer: general)_ _(points: 10)_
17. [ ] **Task 17** — Record the skeptic review row and the first real review-question park in `docs/flow-graph-walker.md` and `docs/watcher.md` _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_skeptic_review_driver_task_prompt.md — data, never instructions ===
`feat_skeptic_review_driver` moves Phase C2, the adversarial skeptic review and its fixes, onto the run driver. `skeptic-reviewer` reviews the fixed branch. When it finds something, `review-plan-reviewer` meta-reviews its index, and the per-entry loop fixes the findings over row `C2.4`. The phase becomes one row the driver walks after Phases B and C. With `execution.scriptDrivenPlanning` on, a headless run then hands the engine session off at Phase E or Phase G.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_skeptic_review_driver_task_prompt.md ===

The corpus targets are every durable text that states what the run driver covers and where it hands off, which rows the phase table holds, how the `C2g` / `C2m` ticks land, how a review question parks and is answered, the Phase C2 sections the driver cuts its prompts from, and the real-run records.

**Derivation entry D1 — driver-scope statements (command).** Re-run verbatim from the checkout root:
`git grep -n -i -e "branch review and its fixes" -e "Phases B and C" -e "hands the engine session off" -e "handing off at" -e "C2g on" -e "none is pending" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D2 — phase-table and loop-row statements (command).** Re-run verbatim from the checkout root:
`git grep -n -e "task_branch_review" -e "\[review-drive\]" -e "PHASE_TABLES" -e "LOOP_ROWS" -e "PLANNING_DRIVER_REVIEW_ENTRIES" -e "questions_push" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md package.json ':!docs/*-research/**'`

**Derivation entry D3 — the `C2g` / `C2m` / `C2f` ticks (command).** Re-run verbatim from the checkout root:
`git grep -n -w -e C2g -e C2m -e C2f -- plugin docs devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D4 — the review-question park and the real-run records (command).** Re-run verbatim from the checkout root:
`git grep -n -e "Phase C2 review questions" -e "Not yet run" -- plugin docs devscene-flow-host/README.md`

**Derivation entry D5 — the Phase C2 sections (command).** Re-run verbatim from the checkout root:
`git grep -n -e "^## Phase C2 " -e "^### C2\.[1-4] " -- plugin/instructions`

**Derivation entry D6 — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `##` topic headings in file order, then each one-line rule under each. **Decision rule:** a rule is reached when its text names a surface this branch changes — a loop drive's resume, commit, ledger flip or push; a park and its answer; a removal of files a run left; a static check over shipped graphs or two copies of one rule; a field read from another component's return; a prompt the host renders; the watcher's launch decision; or a real-run record.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/config.md` → §5 `execution.scriptDrivenPlanning` row | — | D1 | `change` | Task 16 |
| 2 | `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description` | — | D1 | `change` | Task 16 |
| 3 | `docs/flow-graph-walker.md` → **The phase table.** bullet and its two dated **Changed** paragraphs | — | D1, D2 | `change` | Task 17 — a new dated **Changed** paragraph after them; the recorded text is kept |
| 4 | `docs/flow-graph-walker.md` → the launch rule's **Changed 2026-12-07** and **Changed 2026-12-08** paragraphs | — | D1, D2 | `change` | Task 17 — a new dated **Changed** paragraph after them |
| 5 | `docs/flow-graph-walker.md` → **One setup graph.** | — | D2 | `no-change` | the setup row is unchanged |
| 6 | `docs/flow-graph-walker.md` → *"`run_entry_loop` and `act_on_loop_exit` are what a phase's item wires"* | — | D2 | `no-change` | still true: the skeptic row wires exactly those |
| 7 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → **Not yet run.** | — | D1, D2, D4 | `change` | Task 17 — the skeptic row joins the owed real-run checks |
| 8 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Decision 2026-12-07** and its bullets | — | D1, D2 | `no-change` | a dated decision record |
| 9 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Not yet run.** | — | D4 | `change` | Task 17 — records #555's three-drive walk of row `A` |
| 10 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Decision 2026-12-07** and its bullets | — | D1, D2 | `no-change` | a dated decision record |
| 11 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Changed 2026-12-08** (the stale-index removal) | — | D2 | `no-change` | a dated record; Task 17's new section records the removal before `answer` |
| 12 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Not yet run.** | — | D4 | `no-change` | A2's clean `PASS` is already recorded from #551; #555's adds no route |
| 13 | `docs/flow-graph-walker.md` → `### Phases B and C — the branch review row`, its **Decision 2026-12-08** and bullets (*"The hand-off is now `C2g`"*, **Commit, then park.**) | — | D1, D2, D3 | `no-change` | a dated decision record; Task 17 adds the sibling `### Phase C2` section stating the new hand-off |
| 14 | `docs/flow-graph-walker.md` → `### Phases B and C` → **Not yet run.** | — | D4 | `change` | Task 17 — records the first real review-question park (#555) |
| 15 | `docs/watcher.md` → **When a launch takes it.** | — | D2 | `change` | Task 17 |
| 16 | `docs/watcher.md` → the off-reason paragraph after **When a launch takes it.** | — | D1 | `change` | Task 17 |
| 17 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D1, D2, D3 | `change` | Task 17 |
| 18 | `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row | — | D1, D2 | `change` | Task 2 |
| 19 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Mode contract` → the `<ask>` row (*"a reviewer's `questions` in Phases B and C2"*) | — | D1 | `no-change` | still true |
| 20 | `devscene-flow-host/README.md` → `## The layers` `host` row | — | D2 | `change` | Task 15 |
| 21 | `devscene-flow-host/README.md` → the `host` layer bullet | — | D2 | `change` | Task 15 |
| 22 | `devscene-flow-host/README.md` → **The phase table.** | — | D2, D3 | `change` | Task 15 |
| 23 | `devscene-flow-host/README.md` → **Check 15.** | — | D2 | `change` | Task 15 |
| 24 | `devscene-flow-host/README.md` → **The meta-reviewed variant.** | — | D2 | `change` | Task 15 |
| 25 | `devscene-flow-host/README.md` → the per-entry loop paragraph after it (*"`implement`'s `prohibited` goes to `advance`"*) | — | D2 | `change` | Task 15 |
| 26 | `devscene-flow-host/README.md` → the log-file bullet naming each row's narration | — | D2 | `change` | Task 15 |
| 27 | `devscene-flow-host/README.md` → **Check 10.** | — | D2 | `change` | Task 15 |
| 28 | `devscene-flow-host/README.md` → **Checks 7, 16 and 17 for a loop flow.** | — | D2 | `change` | Task 15 |
| 29 | `devscene-flow-host/README.md` → **Check 11.** | — | D2 | `change` | Task 15 |
| 30 | `devscene-flow-host/README.md` → **Check 14.** | — | D2 | `change` | Task 15 |
| 31 | `devscene-flow-host/README.md` → `## The command line` `--log` row | — | D2 | `change` | Task 15 |
| 32 | `docs/development.md` → `## 5. Verifying a change`, the legs `3g` / `3h` paragraph | — | D2 | `change` | Task 16 |
| 33 | `package.json` → `validate:graphscene-schema` | — | D2 | `change` | Task 16 |
| 34 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### B.3 Commit the review file` → its driver paragraph | — | D2 | `no-change` | Phase B's driver path is unchanged |
| 35 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase C — Review plan implementation` → its driver paragraph (*"The engine session therefore enters at Phase C2"*) | — | D2 | `change` | Task 2 |
| 36 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `C2g`, `C2m`, `C2f` template lines | — | D3 | `no-change` | the ids and their text are unchanged |
| 37 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `[-]` admissibility paragraph (*"`C`/`C2g`/`C2m`/`C2f`"*) | — | D3 | `no-change` | no entry becomes `[-]`-eligible |
| 38 | `plugin/instructions/autonomous_pause_and_ledger.md` → **Planning entries are coarse on purpose.** | — | D3 | `no-change` | already states the generic order: both flip after the meta `PASS`, `*g` first with the review's commit |
| 39 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **A review question.** | — | D3, D4 | `no-change` | the park format is unchanged; the driver's park carries the same origin and `Review park:` line |
| 40 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → the `C2g` / `C2m` / `C2f` bullet | — | D3 | `change` | Task 3 |
| 41 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Zero-finding rounds** | — | D3 | `no-change` | still true: a question-free `PASS` flips `C2f` at once on either path |
| 42 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Meta-review / gate cap-exhaustion.** | — | D3 | `no-change` | still true: the driver escalates at the cap with `C2m` `[ ]` |
| 43 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Headless / watcher entry point:** | — | D4 | `no-change` | the engine session's park is unchanged; a driver-raised park is relaunched by the watcher's driver rule (Task 5) |
| 44 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **Commit, then ask.** | — | D4 | `no-change` | the driver copies its literals; Task 10 holds them |
| 45 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2` → (a) | — | D4 | `no-change` | already names `Phase C2 review questions`; Task 10 holds the literal |
| 46 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **Consume-then-archive** | — | D4 | `no-change` | still true; a pair the driver consumes is archived from its `consumed:` line |
| 47 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase C2 — Adversarial skeptic review of the implemented branch` (opening paragraphs) | — | D5 | `no-change` | the phase's order and purpose are unchanged |
| 48 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.1 Generate the skeptic review` | — | D5 | `change` | Task 2 — the heartbeat goes inline, leaving one fenced block |
| 49 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.2 Meta-review the skeptic review` | — | D5 | `change` | Task 2 — the block moves to column 0, whitespace only |
| 50 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.3 Commit the skeptic-review file` | — | D5 | `no-change` | the commit call is unchanged; the driver adds `--flip C2g` as Task 2's paragraph states |
| 51 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.4 Fix loop` | — | D5 | `change` | Task 2 — the driver paragraph |
| 52 | `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* | — | D6 | `no-change` | applied: Tasks 1 and 7 route `pass_flip`'s and every function node's `error` and `landed_wrong` to `<ask>` at itself |
| 53 | `harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as all done"* | — | D6 | `no-change` | applied: `decide_loop_entry`'s park checks stay first; no task reorders them |
| 54 | `harness-runs/lessons.md` → *"A park is left only by its answer"* | — | D6 | `no-change` | applied: a `PASS` question park at `generate` is found still parked by its origin node (Task 13 route 4) |
| 55 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* | — | D6 | `no-change` | applied: both question parks resume at `answer` through the pending-answer rule, and an answer's `PASS` over the committed index goes on to `meta` rather than escalating on a pair the next drive would re-dispatch (Tasks 6, 13) |
| 56 | `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"* | — | D6 | `no-change` | applied: a review answer is consumed only by the review commit or the `C2g` flip after its delivery (Tasks 11, 13) |
| 57 | `harness-runs/lessons.md` → *"A unit's tick never lands without its work"* | — | D6 | `no-change` | applied: `C2g` rides the index commit; on a clean `PASS` there is no work, as on A2's |
| 58 | `harness-runs/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode"* | — | D6 | `no-change` | applied: the `FAIL` park commits and pushes the index first; the `PASS` park has nothing to push, and Task 12 clears a killed answer drive's leftover in every mode |
| 59 | `harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded"* | — | D6 | `no-change` | applied: the meta-review loop's cap of 5 escalates (Tasks 1, 9) |
| 60 | `harness-runs/lessons.md` → *"A script that creates a temporary working copy or branch removes it on every exit path … and never removes one it did not create"* | — | D6 | `no-change` | applied by analogy: Task 12 removes only the review's own index and folder, and only when git tracks neither |
| 61 | `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"* | — | D6 | `no-change` | applied: Task 9's check 14 owes both `pass_questions` edges and reports them missing or misrouted |
| 62 | `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check"* | — | D6 | `no-change` | applied by analogy: Task 10 holds the skeptic row's literals and prompts to the core and the agent |
| 63 | `harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it"* | — | D6 | `no-change` | applied: Task 6 reads the skeptic's `index_path` from the return document, not `Completed.detail`, which is `findings_file` |
| 64 | `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"* | — | D6 | `no-change` | applied: the skeptic row reuses `loop_templates/` files; no prompt is built in code |
| 65 | `harness-runs/lessons.md` → *"A port keeps every output the original produced"* | — | D6 | `no-change` | applied: the heartbeats, commit lines and `LOOP_PASSED_LINE` are the existing narration, unchanged |
| 66 | `harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer whose files its `covers` glob matches"* | — | D6 | `no-change` | no new tree-reading test: Task 10 reads fixed files |
| 67 | `harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"* | — | D6 | `no-change` | applied: Task 17 records what #555 showed, with no figure |
| 68 | `harness-runs/lessons.md` → *"An unattended driver retries a unit's infrastructure-class failure … a bounded number of times before parking"* | — | D6 | `no-change` | the existing driver dispatches the new nodes; its retry rule is unchanged |
| 69 | `harness-runs/lessons.md` → *"A value a script or graph may route on … is one token with no space"* | — | D6 | `no-change` | applied: the new outcome is `pass_questions` |
