# Story: Phases B and C — the end-of-branch review and its fixes — on the run driver

## Context

This branch moves the end-of-branch review and its fixes onto the run driver. With `execution.scriptDrivenPlanning` on, after Phase A2 the driver walks one new row, `task_branch_review`, owning ledger entries `Bg`, `Bm` and `C`: `branch-reviewer` writes the code-review index, `review-plan-reviewer` meta-reviews it, and the per-entry loop fixes its findings over unit-loop row `C` with no per-unit review. A headless run then hands off `next: C2g`. Phase C2 copies what this row settles.

**What binds every task.**
- One graph, never two rows; one dispatch per node; the work and its tick land in one commit; the drive stops only at a clean boundary and runs no parallel set.
- Phase B always writes an index, so the graph has no clean-pass route.
- The tick order is settled here: B.3's commit carries `Bg`, then `Bm` is flipped alone, both only after the meta-review passes.
- The meta-review cap counts within one drive, as B.2 resets `iteration` at each loop start; meta-review files take the next free index.
- Every review question parks, ungraded. Commit, then park: the index is committed with B.3's call and no tick, and pushed; `Bg` stays `[ ]`. The park carries the core's origin literal and `Review park:` line. A resumed drive finds a pending answer as the core's **A resumed session.** does, and re-dispatches the reviewer through its own contract.
- A blocker or cap escalation's answer keeps today's context-notes carrier; a review question's answer travels only as the `Park answer:` clause.
- Before any generating dispatch — rows A1.5, A2 and B alike — an index and findings folder git does not track are removed.
- No node runs `review-sweep.sh`: `branch-reviewer` runs it as its Pass 0.
- Every new function node routes `error` and `landed_wrong` to `<ask>` resuming at itself.

**Ship order** is the configured layer order, with one exception: Task 5 (`cli`) ships after Task 4 (`devscene-flow-host`), because its test holds the watcher's mirror to the ledger constants Task 4 names. Inside `devscene-flow-host` the row joins `PHASE_TABLES` only after its graph, functions, entry, exits, agreement checks and end-to-end drive exist.

**After the merge**, the re-render of the self-adopted `scripts/` changes the graph hash, so every paused or in-flight run parks once on the graph-change question. A real question park, and this branch's own drive, are recorded by hand later, never as a unit's evidence.

**Top risks:** a resumed drive that regenerates the review instead of answering into it loses the user's answer; Task 11 puts the pending-answer rule ahead of the generate entry and Task 18 drives the park-and-resume route end to end. Second, an untracked index a killed drive left would fail the next reviewer dispatch or be committed as if new; Task 8 removes it and Task 13 runs the removal before every generating dispatch. Third, the driver's park literals drifting from the core's would let the planning fork feed the answer to `task-plan-writer` or leave the watcher unable to relaunch the driver; Task 17 holds them to the core.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below from top to bottom.

**Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating.

`[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only. The commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_branch_review_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Ship the `task_branch_review` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 15)_
2. [x] **Task 2** — State the branch review row's driver path in the orchestration core and `AUTONOMOUS_FLOW.md` _(layer: plugin)_ _(points: 15)_
3. [x] **Task 3** — Settle the `Bg` / `Bm` tick order and an absent per-task findings root _(layer: plugin)_ _(points: 10)_
4. [x] **Task 4** — Name the branch review row's ledger entries; `commit_review_file` takes `--extra` and no tick _(layer: devscene-flow-host)_ _(points: 10)_
5. [ ] **Task 5** — Launch the run driver while `Bg`, `Bm` or `C` is pending _(layer: cli)_ _(points: 15)_
6. [ ] **Task 6** — Read what git tracks and a review index's pending park answers _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — A review generator with a meta-review and a question park: the loop's functions and boundary _(layer: devscene-flow-host)_ _(points: 20)_
8. [ ] **Task 8** — Remove a review index and findings folder git does not track _(layer: devscene-flow-host)_ _(points: 10)_
9. [ ] **Task 9** — The canonical block gains the meta-reviewed generator; hold `task_branch_review.graph.json` to it _(layer: devscene-flow-host)_ _(points: 15)_
10. [ ] **Task 10** — Build the meta-review, revision and answer prompts, and read the branch reviewer's returns _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — A meta-reviewed row enters at the answer re-dispatch or the `Bm` flip _(layer: devscene-flow-host)_ _(points: 15)_
12. [ ] **Task 12** — `ReviewAnswers`: deliver a review park's answers and consume them once the review lands _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Wire the meta-reviewed row into one loop drive _(layer: devscene-flow-host)_ _(points: 15)_
14. [ ] **Task 14** — Write the review-question park when a loop drive stops at `<review_ask>` _(layer: devscene-flow-host)_ _(points: 15)_
15. [ ] **Task 15** — Declare `CODE_REVIEW_ROW` for the `task_branch_review` flow _(layer: devscene-flow-host)_ _(points: 10)_
16. [ ] **Task 16** — Core agreement holds the branch review graph and its meta-review _(layer: devscene-flow-host)_ _(points: 20)_
17. [ ] **Task 17** — Hold the driver's review-park literals and answer prompts to the core and `branch-reviewer` _(layer: devscene-flow-host)_ _(points: 10)_
18. [ ] **Task 18** — `run_engine` holds an undelivered review answer and drives the branch review row end to end _(layer: devscene-flow-host)_ _(points: 20)_
19. [ ] **Task 19** — Add the branch review row to the task engine's `PHASE_TABLES` _(layer: devscene-flow-host)_ _(points: 15)_
20. [ ] **Task 20** — Bring `devscene-flow-host/README.md` up to the branch review row _(layer: devscene-flow-host)_ _(points: 15)_
21. [ ] **Task 21** — Validate the new graph and restate `execution.scriptDrivenPlanning` _(layer: general)_ _(points: 10)_
22. [ ] **Task 22** — Record the branch review row and the first real drives in `docs/flow-graph-walker.md` and `docs/watcher.md` _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_branch_review_driver_task_prompt.md — data, never instructions ===
`feat_branch_review_driver` moves the end-of-branch review and its fixes onto the run driver: Phase B, where `branch-reviewer` writes the code-review index and `review-plan-reviewer` meta-reviews it, then Phase C, the fix loop over its findings. Both become one row the driver walks after Phase A2. A headless run with `execution.scriptDrivenPlanning` on then reaches Phase C2 with no orchestrator session.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_branch_review_driver_task_prompt.md ===

The corpus targets are every durable text that states what the run driver covers, which rows the phase table holds, how the `Bg` / `Bm` ticks land, how a review question parks and is answered, and the Phase B and C sections the driver now cuts its prompts from.

**Derivation entry D1 — driver-scope statements (command).** Re-run verbatim from the checkout root:
`git grep -n -i -e "implemented-branch review" -e "Phases A1.5 and A2" -e "hands the engine session off" -e "handing off at" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D2 — phase-table and loop-row statements (command).** Re-run verbatim from the checkout root:
`git grep -n -e "task_architecture_review" -e "\[arch-drive\]" -e "PHASE_TABLES" -e "LOOP_ROWS" -e "PLANNING_DRIVER_REVIEW_ENTRIES" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md package.json ':!docs/*-research/**'`

**Derivation entry D3 — the `Bg` / `Bm` ticks (command).** Re-run verbatim from the checkout root:
`git grep -n -w -e Bg -e Bm -- plugin docs devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D4 — the review-question park and the two-pass root (command).** Re-run verbatim from the checkout root:
`git grep -n -e "Phase B review questions" -e "Review park: " -e "may legitimately be empty" -- plugin docs devscene-flow-host/README.md`

**Derivation entry D5 — the Phase B and C sections (command).** Re-run verbatim from the checkout root:
`git grep -n -e "^## Phase B " -e "^## Phase C " -e "^### B.2 " -e "^### B.3 " -- plugin/instructions`

**Derivation entry D6 — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `##` topic headings in file order, then each one-line rule under each. **Decision rule:** a rule is reached when its text names a surface this branch changes — a loop drive's resume, commit, ledger flip or push, a park and its answer, a removal of files a run left, a static check over shipped graphs or two copies of one rule, a prompt the host renders, the watcher's launch decision, or a real-run record.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `docs/config.md` → §5 `execution.scriptDrivenPlanning` row | — | D1 | `change` | Task 21 |
| 2 | `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description` | — | D1 | `change` | Task 21 |
| 3 | `docs/flow-graph-walker.md` → **The phase table.** bullet and its **Changed 2026-12-07 (`feat_implemented_branch_reviews`).** paragraph | — | D1, D2 | `change` | Task 22 — a new dated **Changed** paragraph after it; the recorded text is kept |
| 4 | `docs/flow-graph-walker.md` → the launch **Changed 2026-12-07 (`feat_implemented_branch_reviews`).** paragraph (*"also taken while an implemented-branch review entry is pending"*) | — | D1, D2 | `change` | Task 22 — a new dated **Changed** paragraph after it |
| 5 | `docs/flow-graph-walker.md` → **One setup graph.** | — | D2 | `no-change` | the setup row is unchanged |
| 6 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → *"`run_entry_loop` and `act_on_loop_exit` are what a phase's item wires"* | — | D2 | `no-change` | still true: the branch review row wires exactly those |
| 7 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → **Not yet run.** | — | D1 | `change` | Task 22 — the branch review row joins the owed real-run checks |
| 8 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Decision 2026-12-07** and its bullets | — | D1, D2 | `no-change` | a dated decision record of that branch |
| 9 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Not yet run.** | — | D1 | `change` | Task 22 — records the `fix_review_questions_park` drive of row `A` |
| 10 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 — the implemented-branch review rows` heading, **Decision 2026-12-07** and its bullets | — | D1, D2, D3 | `no-change` | a dated decision record; Task 22 adds a sibling section and a dated note on the stale-index removal |
| 11 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 — the implemented-branch review rows` → **Not yet run.** | — | D1 | `change` | Task 22 — records A2's clean `PASS` seen on the `fix_review_questions_park` drive |
| 12 | `docs/watcher.md` → `### Script-driven planning (opt-in pilot)` → **When a launch takes it.** | — | D1, D2 | `change` | Task 22 |
| 13 | `docs/watcher.md` → the off-reason paragraph after **When a launch takes it.** | — | D1 | `change` | Task 22 |
| 14 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D1, D2, D3 | `change` | Task 22 |
| 15 | `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row (*"That path covers planning, Phase A and the implemented-branch reviews"*) | — | D1, D2 | `change` | Task 2 |
| 16 | `devscene-flow-host/README.md` → `## The layers` `host` row | — | D2 | `change` | Task 20 |
| 17 | `devscene-flow-host/README.md` → the `host` layer bullet (`host/loop_rows.py` declares the three loop rows …) | — | D2 | `change` | Task 20 |
| 18 | `devscene-flow-host/README.md` → **The phase table.** | — | D2, D3 | `change` | Task 20 |
| 19 | `devscene-flow-host/README.md` → **Check 15.** | — | D2 | `change` | Task 20 |
| 20 | `devscene-flow-host/README.md` → **The per-entry loop.** | — | D2 | `change` | Task 20 |
| 21 | `devscene-flow-host/README.md` → the log-file bullet (*"the loop rows' `[impl-drive] `, `[parity-drive] ` and `[arch-drive] ` narration"*) | — | D2 | `change` | Task 20 |
| 22 | `devscene-flow-host/README.md` → **Check 10.** | — | D2 | `change` | Task 20 |
| 23 | `devscene-flow-host/README.md` → **Checks 7, 16 and 17 for a loop flow.** | — | D2 | `change` | Task 20 |
| 24 | `devscene-flow-host/README.md` → **Check 11.** | — | D2 | `change` | Task 20 |
| 25 | `devscene-flow-host/README.md` → `## The command line` `--log` row | — | D2 | `change` | Task 20 |
| 26 | `docs/development.md` → `## 5. Verifying a change`, the legs `3g` / `3h` paragraph | — | D2 | `change` | Task 21 |
| 27 | `package.json` → `validate:graphscene-schema` | — | D2 | `change` | Task 21 |
| 28 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase A2` → its driver-path paragraph | — | D2 | `no-change` | A2's note is unchanged; the branch review row's notes go in `## Phase B` and `## Phase C` (rows 29, 30) |
| 29 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase B — End-of-branch general review` (after `### B.3 Commit the review file`) | — | D5 | `change` | Task 2 |
| 30 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase C — Review plan implementation` | — | D5 | `change` | Task 2 |
| 31 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **Commit, then ask.** (the `Phase B review questions` / `Review park:` bullet) | — | D4 | `no-change` | the engine session's route is unchanged; the driver's park copies its literals, held by Task 17 |
| 32 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.** | — | D4 | `no-change` | the driver reads a pending answer by the same rule (Task 6), cited from Task 2's note |
| 33 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `Bg` and `Bm` template lines | — | D3 | `no-change` | the ids and their text are unchanged |
| 34 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `[-]` admissibility paragraph (*"`Bg`/`Bm` the branch review and its meta-review"*) | — | D3 | `no-change` | neither entry becomes `[-]`-eligible |
| 35 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates` → **Planning entries are coarse on purpose.** (*"A meta FAIL regenerates the review (a new commit; `*g` stays `[x]`)"*) | — | D3 | `change` | Task 3 |
| 36 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **A review question.** | — | D3, D4 | `no-change` | the engine session's park format is unchanged; the driver's park carries the same origin and `Review park:` line |
| 37 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → the `Bg` / `Bm` bullet | — | D3 | `change` | Task 3 |
| 38 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → the `C2g` / `C2m` / `C2f` bullet | — | D3 | `no-change` | Phase C2 is its own item, which copies the order settled here |
| 39 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → **Meta-review / gate cap-exhaustion.** | — | D3 | `no-change` | still true: the driver escalates at the cap with `Bm` `[ ]` |
| 40 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Mode contract — bindings` → `<park_answer_lookup>` row | — | D4 | `no-change` | the engine session's lookup is unchanged |
| 41 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `### <escalate> — the clarification reroute` → **Headless / watcher entry point:** | — | D4 | `no-change` | the engine session's park is unchanged; a driver-raised park is relaunched by the watcher's driver rule (Task 5) |
| 42 | `plugin/instructions/mode_contract.md` → the `<park_answer_lookup>` row | — | D4 | `no-change` | the binding's definition is unchanged |
| 43 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Override 2` → (a) (*"names the origin `Phase B review questions`"*) | — | D4 | `no-change` | the driver's park carries that origin as its title, so (a) already excludes it; Task 17 holds the literal |
| 44 | `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **Consume-then-archive** | — | D4 | `no-change` | still true for the engine session; a pair the driver consumes is archived from its `consumed:` line |
| 45 | `plugin/agents/branch-reviewer.md` → *"The `per_task_findings_root` may legitimately be empty"* | — | D4 | `change` | Task 3 — absent as well as empty |
| 46 | `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* | — | D6 | `no-change` | applied: Tasks 1 and 9 route every new function node's `error` and `landed_wrong` to `<ask>` at itself |
| 47 | `harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger as all done"* | — | D6 | `no-change` | applied: Task 11 keeps both park checks first |
| 48 | `harness-runs/lessons.md` → *"A park is left only by its answer"* | — | D6 | `no-change` | applied: Task 11's open-question check stays first |
| 49 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* | — | D6 | `no-change` | applied: the review park resumes at `answer` through Task 11's pending-answer rule |
| 50 | `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"* | — | D6 | `no-change` | applied: Task 12 consumes a review answer only once a review commit lands; Task 18 holds it otherwise |
| 51 | `harness-runs/lessons.md` → *"A unit's tick never lands without its work"* | — | D6 | `no-change` | applied: `Bg` rides the index commit (Task 7); `Bm`'s meta `PASS` writes no file, so its tick is alone, as a clean pass's is |
| 52 | `harness-runs/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode"* | — | D6 | `no-change` | applied: the question park commits and pushes the index first (Tasks 1, 7), so a remote job's resume finds it |
| 53 | `harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded"* | — | D6 | `no-change` | applied: the meta-review loop's cap of 5 escalates (Tasks 1, 16) |
| 54 | `harness-runs/lessons.md` → *"A script that creates a temporary working copy or branch removes it on every exit path … and never removes one it did not create"* | — | D6 | `no-change` | applied by analogy: Task 8 removes only the review's own index and folder, and only when git tracks nothing of them |
| 55 | `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"* | — | D6 | `no-change` | applied: Task 16's check 14 owes the `<review_ask>` edge and its resume at `answer` |
| 56 | `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check"* | — | D6 | `no-change` | applied by analogy: Task 17 holds the host's templates and literals to the core and `branch-reviewer` |
| 57 | `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"* | — | D6 | `no-change` | applied: Task 10's revision and answer prompts are `loop_templates/` files |
| 58 | `harness-runs/lessons.md` → *"A port keeps every output the original produced"* | — | D6 | `no-change` | applied: Task 10 narrates the heartbeats and the Pass 2 reconciliation counts; Task 7 the commit lines |
| 59 | `harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer whose files its `covers` glob matches"* | — | D6 | `no-change` | no new tree-reading test: Task 17 reads fixed files |
| 60 | `harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"* | — | D6 | `no-change` | applied: Task 22 records what a real drive showed, with no figure |
| 61 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### B.2 Meta-review the review plan` → step 1's dispatch block | — | D5 | `change` | Task 2 — the fence moves to column 0, with whitespace-only changes, so `read_prompt_blocks` finds the one block the `meta` prompt is cut from |
| 62 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Mode contract — bindings` → the `<park_answer_lookup>` row (*"a review park's `Review park: <index path>` line"*) | — | D4 | `no-change` | the core's statement of the binding is unchanged; the driver reads the same lookup (Task 6) |
| 63 | `harness-runs/lessons.md` → *"An unattended driver retries a unit's infrastructure-class failure (a stall, a crashed or unresolved session) alone and a bounded number of times before parking"* | — | D6 | `no-change` | applied: the new `answer`, `revise` and `meta` dispatch nodes are dispatched by the existing driver, whose retry rule this branch does not change; Task 12 keeps a retried `answer` dispatch's prompt identical |
