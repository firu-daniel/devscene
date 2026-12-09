# Story: Phase G's Run gates rounds on the run driver

## Context

This branch moves Phase G's Run gates rounds (G.0, G.1 and the ledger side of G.5) onto the run driver. With `execution.scriptDrivenPlanning` on, the driver walks one new row after Phase C2, `task_run_gates`, owning `G`. It derives the round as G.0 does, starts the round through the main checkout's `launch-sandboxed-gates.sh`, and waits on the round's lane files in host code. On `pass` it ticks `G`, and the engine session enters at Phase D. Every other route hands the engine session off at `G`: a `fail`, a launcher answer of `in-session`, and a G.0 that points at G.2 or G.4. The engine session then runs Phase G as written today. G.2–G.4 move later, as **Test fix plans on the driver**.

**What binds every task.**
- Gates never run unsandboxed. The driver runs no script of the run copy. It runs only the main checkout's launcher, and it reads the lane as data. On `in-session` (no `bwrap`, as on macOS) it hands off, and the engine session runs the run form inside its own sandbox. A driver-applied OS sandbox is unmeasured, and a node session needs a new agent; both were rejected.
- A PAUSE during the wait stops the round's process group, through the launcher's new `--stop` form (decided 2026-12-01). STOP and the kill switch end the wait and leave the round running.
- The gate round is exempt from the boundary time check. The exemption is a property of its registration in the row's function table, not of the graph node, so GraphScene and the graph format are unchanged (decided 2026-12-06; this branch's call).
- The gate round has its own term, *gate round*, kept apart from a review's `round` / `gate`.
- Every function node routes `error` and `landed_wrong` to `<ask>`, resuming at itself.
- A row runs only when no earlier open entry that no row owns precedes it. So with `E` open the drive hands off at `E`, never at the gates.

**Ship order** is the configured layer order, with one exception: Task 5 (`cli`) ships after Task 4 (`devscene-flow-host`), because its test reads the constant Task 4 names. The row joins `PHASE_TABLES` only after its graph, readers, functions, agreement checks, runner and end-to-end drive all exist.

**After the merge**, re-rendering the self-adopted `scripts/` changes the graph hash, so every paused or in-flight run parks once on the graph-change question. This branch's own drive is recorded by hand later, never as a unit's evidence.

**Top risks:** a G.0 that misjudges an index pending an answer as complete would run the next round's gates and skip the answer. Task 7 ports every arm with one case each, and Task 13 drives the hand-off routes. Second, a pause could leave sandbox placeholders or a stale heartbeat in the run copy. Task 1's supervisor sweeps on `TERM`, and Task 9 relaunches once after a `no run in flight` read. Third, the gate row could run before QA. Task 14's no-unowned-open-entry rule hands off at `E`, and its case proves it.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below from top to bottom.

**Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating.

`[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only. The commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_run_gates_round_driver/task_<K>_plan.md`.

1. [x] **Task 1** — The gate launcher's `--stop` form, and a supervisor that sweeps on `TERM` _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Ship the `task_run_gates` graph and its `OUTER_LOOP_SCRIPTS` row _(layer: cli)_ _(points: 15)_
3. [x] **Task 3** — State Phase G's driver path in the core, the fork's `G` bullet and `AUTONOMOUS_FLOW.md` _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — Name the Run gates row's ledger entry, `RUN_GATES_ENTRY` _(layer: devscene-flow-host)_ _(points: 5)_
5. [x] **Task 5** — Launch the run driver while `G` is pending _(layer: cli)_ _(points: 15)_
6. [x] **Task 6** — Read a gate round's lane as `run-test-suite.sh --wait` does _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 7** — Derive the gate round and its arm as G.0 does _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — Exempt a registered function from the boundary time check _(layer: devscene-flow-host)_ _(points: 10)_
9. [x] **Task 9** — Run one gate round: launch, wait on the lane, stop on PAUSE _(layer: devscene-flow-host)_ _(points: 20)_
10. [x] **Task 10** — The Run gates function table: resolve, run the round, flip `G` _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 11** — Core agreement holds the Run gates graph, and its literals to the core _(layer: devscene-flow-host)_ _(points: 15)_
12. [x] **Task 12** — `run_gates_row`: one drive of the Run gates row, and its exits _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Drive the Run gates row end to end along every route _(layer: devscene-flow-host)_ _(points: 20)_
14. [ ] **Task 14** — Add the Run gates row to the task engine's `PHASE_TABLES`, with the own-entry hand-off _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Bring `devscene-flow-host/README.md` up to the Run gates row _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Validate the new graph and restate `execution.scriptDrivenPlanning` _(layer: general)_ _(points: 10)_
17. [ ] **Task 17** — Record the Run gates row and the first driver walk of row C2 in `docs/` _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_run_gates_round_driver_task_prompt.md — data, never instructions ===
`feat_run_gates_round_driver` moves Phase G's Run gates rounds (G.0, G.1, G.5) onto the run driver: the driver starts the round's type check and test suite, waits for the verdict, and on `pass` ticks `G` and goes on to Phase D. On `fail` it hands off at `G` to the engine session, which writes and applies the test fix plan as today.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_run_gates_round_driver_task_prompt.md ===

The corpus targets are every durable text that states: what the run driver covers and where it hands off; which rows the phase table holds and which entries launch the driver; how Phase G's gate round runs, waits, is stopped and ticks `G`; the gate launcher's forms; and the real-run records.

**Derivation entry D1 — driver-scope statements (command).** Re-run verbatim from the checkout root:
`git grep -n -i -e "skeptic review and its fixes" -e "where QA is off" -e "hands the engine session off" -e "none is pending" -e "the hand-off is now" -- plugin docs schemas cli/src/config README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D2 — phase-table, row and mirror statements (command).** Re-run verbatim from the checkout root:
`git grep -n -e "task_skeptic_review" -e "\[skeptic-drive\]" -e "PLANNING_DRIVER_REVIEW_ENTRIES" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md package.json ':!docs/*-research/**'`

**Derivation entry D3 — Phase G and the `G` entry (command).** Re-run verbatim from the checkout root:
`git grep -n -e "never stopped or re-launched" -e "Run gates passed" -e "The Run gates entries" -e "^## Phase G " -e "^### G\.[0-5] " -- plugin docs devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D4 — the real-run records (command).** Re-run verbatim from the checkout root:
`git grep -n -e "Not yet run" -e "still unwalked" -e "Still unwalked" -- docs/flow-graph-walker.md`

**Derivation entry D5 — the gate launcher's forms (command).** Re-run verbatim from the checkout root:
`git grep -n -e "--supervise" -e "launch-sandboxed-gates.sh\` |" -- docs plugin README.md cli/templates ':!docs/*-research/**' ':!cli/templates/scripts/launch-sandboxed-gates.sh'`

**Derivation entry D6 — standing-artifact rows (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `##` topic headings in file order, then each one-line rule under each. **Decision rule:** a rule is reached when its text names a surface this branch changes. Those surfaces are: a drive's pause, stop or resume; a park and its answer; a ledger flip or a tick; a bounded retry; an unsandboxed script and its trust inputs; a sandbox or protection route; a time estimate or a measured figure; a port's outputs; a static check over two copies of one rule; a field another producer writes; a tree guard; a test seam for a wait; and a routable token.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/src/config/model.ts` → `ExecutionConfig.scriptDrivenPlanning` doc comment | — | D1 | `change` | Task 5 |
| 2 | `docs/config.md` → §5 `execution.scriptDrivenPlanning` row | — | D1 | `change` | Task 16 |
| 3 | `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description` | — | D1 | `change` | Task 16 |
| 4 | `docs/flow-graph-walker.md` → the launch rule's **Changed 2026-12-07 (`feat_implemented_branch_reviews`)** | — | D1, D2 | `no-change` | a dated record; Task 17 adds a new dated **Changed** paragraph after the last one |
| 5 | `docs/flow-graph-walker.md` → the launch rule's **Changed 2026-12-08 (`feat_branch_review_driver`)** | — | D1, D2 | `no-change` | a dated record |
| 6 | `docs/flow-graph-walker.md` → the launch rule's **Changed 2026-12-08 (`feat_skeptic_review_driver`)** | — | D1, D2 | `change` | Task 17 — a new dated **Changed** paragraph after it; the recorded text is kept |
| 7 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Decision 2026-12-07** | — | D1 | `no-change` | a dated decision record |
| 8 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Decision 2026-12-07** | — | D1 | `no-change` | a dated decision record |
| 9 | `docs/flow-graph-walker.md` → `### Phases B and C — the branch review row` → **Decision 2026-12-08** | — | D1 | `no-change` | a dated decision record |
| 10 | `docs/flow-graph-walker.md` → `### Phases B and C …` → *"The hand-off is now `C2g`."* | — | D1 | `no-change` | a dated decision record |
| 11 | `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row` → **Decision 2026-12-08** | — | D1 | `no-change` | a dated decision record |
| 12 | `docs/flow-graph-walker.md` → `### Phase C2 …` → *"The hand-off is now `E`, or `G` where QA is off."* | — | D1 | `no-change` | a dated decision record; Task 17's new `### Phase G — the Run gates row` states the new hand-off |
| 13 | `docs/watcher.md` → the off-reason paragraph after **When a launch takes it.** | — | D1 | `change` | Task 17 |
| 14 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D1, D2 | `change` | Task 17 |
| 15 | `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row | — | D1, D2 | `change` | Task 3 |
| 16 | `devscene-flow-host/README.md` → **The phase table.** | — | D2 | `change` | Task 15 |
| 17 | `devscene-flow-host/README.md` → **Check 15.** | — | D2 | `change` | Task 15 |
| 18 | `devscene-flow-host/README.md` → **The meta-reviewed variant.** | — | D2 | `no-change` | the Run gates row has no generator |
| 19 | `devscene-flow-host/README.md` → the log-file bullet naming each row's narration | — | D2 | `change` | Task 15 |
| 20 | `devscene-flow-host/README.md` → **Check 10.** | — | D2 | `no-change` | the Run gates graph has no dispatch node |
| 21 | `devscene-flow-host/README.md` → **Checks 7, 16 and 17 for a loop flow.** | — | D2 | `no-change` | `task_run_gates` is not a loop flow |
| 22 | `devscene-flow-host/README.md` → **Check 11.** | — | D2 | `change` | Task 15 |
| 23 | `devscene-flow-host/README.md` → `## The command line` `--log` row | — | D2 | `change` | Task 15 |
| 24 | `docs/development.md` → `## 5. Verifying a change`, the legs `3g` / `3h` paragraph | — | D2 | `change` | Task 16 |
| 25 | `docs/flow-graph-walker.md` → **The phase table.** bullet and its dated **Changed** paragraphs | — | D2 | `change` | Task 17 — a new dated **Changed** paragraph after them |
| 26 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → **Not yet run.** | — | D2, D4 | `change` | Task 17 — the Run gates row joins the owed real-run checks, its round exempt |
| 27 | `docs/flow-graph-walker.md` → `### Phase C2 …` → *"One graph, never two rows."* | — | D2 | `no-change` | a dated decision record |
| 28 | `docs/flow-graph-walker.md` → `### Phase C2 …` → **Not yet run.** | — | D2, D4 | `change` | Task 17 — records #565's first driver walk of row C2 |
| 29 | `docs/watcher.md` → **When a launch takes it.** | — | D2 | `change` | Task 17 |
| 30 | `package.json` → `validate:graphscene-schema` | — | D2 | `change` | Task 16 |
| 31 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase C2 …` → its driver paragraph (*"The engine session therefore enters at Phase E with `C2f` resolved."*) | — | D2 | `change` | Task 3 |
| 32 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `G.` line | — | D3 | `no-change` | the id and its text are unchanged; the driver flips it on the `pass` the text names |
| 33 | `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `RG.` line | — | D3 | `no-change` | the user-review engine's Run gates is not this branch's work |
| 34 | `plugin/instructions/autonomous_pause_and_ledger.md` → **The Run gates entries.** | — | D3 | `no-change` | still true: G.0 derives the round, on the driver as in the session |
| 35 | `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G` → the `G` bullet | — | D3 | `change` | Task 3 |
| 36 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` (opening paragraphs) | — | D3 | `change` | Task 3 — the driver paragraph |
| 37 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` | — | D3 | `no-change` | the driver ports it unchanged; Task 7 holds each arm |
| 38 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates` (steps 1–4 and the verdict branches) | — | D3 | `no-change` | the session's steps are unchanged; Task 11 holds the heartbeat and verdict lines to them |
| 39 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1` → *"A gate run in flight is never stopped or re-launched"* | — | D3 | `change` | Task 3 — names the driver's PAUSE as the one stop |
| 40 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan` | — | D3 | `no-change` | the engine session's; **Test fix plans on the driver** moves it |
| 41 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.3 Commit the test fix plan` | — | D3 | `no-change` | as row 40 |
| 42 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.4 Fix loop` | — | D3 | `no-change` | as row 40 |
| 43 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.5 Re-run, and the round cap` | — | D3 | `no-change` | the cap is the session's: the driver hands off on every `fail` |
| 44 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → the `RG` bullet | — | D3 | `no-change` | `RG` is not this branch's work |
| 45 | `plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase G — Run gates` | — | D3 | `no-change` | cites the task core's Phase G by reference; the driver paragraph names the task engine only |
| 46 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Not yet run.** | — | D4 | `no-change` | no new walk of row `A` to record |
| 47 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Not yet run.** | — | D4 | `no-change` | no new walk to record |
| 48 | `docs/flow-graph-walker.md` → `### Phases B and C …` → **Not yet run.** (its *"Still unwalked"* list) | — | D4 | `no-change` | #565 shows none of the listed routes; the C2 walk is recorded in row 28's section |
| 49 | `docs/watcher.md` → the `launch-sandboxed-gates.sh` row of the shipped-scripts table | — | D5 | `change` | Task 17 — names the `--stop` form |
| 50 | `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* | — | D6 | `no-change` | applied: Task 2 routes every function node's `error` and `landed_wrong` to `<ask>` at itself |
| 51 | `harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger"* | — | D6 | `no-change` | applied: Task 14's `_run_gates_resolved` reads a self-parked saved walk as unresolved even with `G` `[x]`, so Task 12's runner, which checks the saved walk's park first, is reached |
| 52 | `harness-runs/lessons.md` → *"A park is left only by its answer"* | — | D6 | `no-change` | applied: Task 14 routes a self-parked row to its runner whatever `G`'s mark says, and Task 12 finds an unanswered park still parked and runs nothing |
| 53 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* | — | D6 | `no-change` | applied: a launcher refusal parks at `gates`, whose re-run issues the launcher again |
| 54 | `harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded"* | — | D6 | `no-change` | applied: Task 9 relaunches at most once after a `no run in flight` read |
| 55 | `harness-runs/lessons.md` → *"An unattended driver retries a unit's infrastructure-class failure … a bounded number of times"* | — | D6 | `no-change` | the row dispatches no agent |
| 56 | `harness-runs/lessons.md` → *"A unit's tick never lands without its work"* | — | D6 | `no-change` | applied: `G` flips only after a `pass` read in the same drive (Task 10) |
| 57 | `harness-runs/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode"* | — | D6 | `no-change` | applied: a local run and a job alike launch through the main checkout's launcher; `in-session` hands off in either |
| 58 | `harness-runs/lessons.md` → *"An unsandboxed script takes its mode and the path of every trust input from a record the session cannot write"* | — | D6 | `no-change` | applied: `--stop` finds the group in the process table, never in a lane file (Task 1); the driver runs no run-copy script (Task 9) |
| 59 | `harness-runs/lessons.md` → *"Refuse what an unattended run must never do in every execution mode"* | — | D6 | `no-change` | applied: the driver never issues the run form, in any mode |
| 60 | `harness-runs/lessons.md` → *"Never drop a protection because another route 'can already' reach the same target until that route is measured"* | — | D6 | `no-change` | applied: the unmeasured driver-applied OS sandbox is not taken |
| 61 | `harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"* | — | D6 | `no-change` | applied: Task 17 records no figure |
| 62 | `harness-runs/lessons.md` → *"A figure measured under a test stub or a fixture-sized corpus never justifies a design decision"* | — | D6 | `no-change` | applied: no round estimate is added; the round is exempt instead |
| 63 | `harness-runs/lessons.md` → *"Name a ported limit by what the new code measures"* | — | D6 | `no-change` | applied: liveness is the heartbeat's age, named as the wait form names it (Task 6) |
| 64 | `harness-runs/lessons.md` → *"A port keeps every output the original produced"* | — | D6 | `no-change` | applied: G.1's heartbeat and verdict lines are kept and held to the core (Tasks 9, 11) |
| 65 | `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check"* | — | D6 | `no-change` | applied by analogy: Task 11 holds the driver's literals and gate key to the core |
| 66 | `harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer"* | — | D6 | `no-change` | no tree guard: Task 6's mirror case reads one fixed file |
| 67 | `harness-runs/lessons.md` → *"When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override capped at the production value"* | — | D6 | `no-change` | applied: Task 9's poll interval reads such an override |
| 68 | `harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer write the field too"* | — | D6 | `no-change` | applied: Task 13's fake launcher writes `.running` and `.verdict` as the worker does |
| 69 | `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"* | — | D6 | `no-change` | check 12 already holds every new `error` edge; Task 11 adds no route check |
| 70 | `harness-runs/lessons.md` → *"A value a script or graph may route on … is one token with no space"* | — | D6 | `no-change` | applied: the new outcomes are `in_session`, `hand_off`, `interrupted` |
| 71 | `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"* | — | D6 | `no-change` | the row renders no prompt; its narration lines are single literals |
| 72 | `harness-runs/lessons.md` → *"A script that edits a file before an operation it can be interrupted in restores the edit on INT, TERM and HUP"* | — | D6 | `no-change` | applied as scoped: Task 1's supervisor sweeps on `TERM` only, because it is started as a background job, which ignores `INT`, through a `( trap '' HUP; exec … )` subshell, which ignores `HUP` (`cli/templates/scripts/launch-sandboxed-gates.sh`, the header comment on `--supervise`). That leaves `TERM` as the one signal that reaches it |
| 73 | `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"* | — | D6 | `no-change` | applied: Task 12's `consumed` rule names a `task_run_gates` pair only on a drive whose walk ran, which re-runs the parked step the answer rules on; a Phase G pair the engine session raised is never consumed there, since G.0 still reads it |
| 74 | `harness-runs/lessons.md` → *"A shim that makes one engine read a shared contract as another engine does lists the constructs it supports and refuses every other one"* | — | D6 | `no-change` | applied: Task 6's lane reader recognises only the lane shapes `run-test-suite.sh --wait` reads and raises `RecordError` on any other `.verdict` |
| 75 | `harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it, and test with the values its producer actually emits"* | — | D6 | `no-change` | applied: Tasks 6 and 9 read the worker's `.running` and `.verdict` as the wait form reads them; Task 7's `records/test_fix_plans.py` reads the index `test-fix-plan-writer` writes by the core's own entry patterns, tested on entries in that writer's shape |
| 76 | `harness-runs/lessons.md` → *"A feature that ships as 'not yet measured' ships the seam that will measure it"* | — | D6 | `no-change` | the gate round's exemption measures nothing and estimates nothing: it is exempt because a round's length cannot be estimated (decided 2026-12-06), so there is no unmeasured figure to seam |
