# Story: Phase G's test fix plan writing on the run driver (G.2, G.3)

## Context

This branch moves Phase G's test fix plan writing onto the run driver. With `execution.scriptDrivenPlanning` on, the `task_run_gates` row keeps G.0 and G.1.

On a `fail` below the round cap it now also runs:
- G.2: one headless `test-fix-plan-writer` session, then `architecture-reviewer` as the gate. A gate `FAIL` re-dispatches the writer, under the cap of 5.
- G.3's commit, then a push.

The committed index then decides:
- **Open entries** hand the engine session off at `G`, whose G.0 takes the `fix` arm to G.4.
- **A no-code answer** re-runs the next round's gates on the driver.
- **Nothing fixable** raises the `fixable: 0` park. Its answer brings the driver back in G.0's answer mode.

The driver still hands off at `G` on `in-session`, on G.0's `fix` arm, and on a `fail` at `MAX_GATE_ROUNDS`, where the session escalates. G.4's fix loop and the cap park belong to the next item, **Test fix loop on the driver**.

**What binds every task.**
- No new row and no new ledger entry. The same graph grows, so the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror does not change.
- G.0 is derived from the tree on every call. "Under the `Park answer:` clause" means G.0's arm is `answer`. Nothing about the round is carried in memory.
- The prompts are package data, held byte for byte to G.2's text. The core's G.0–G.5 do not change.
- A G.2 park names the index only where G.2 says to, and it is raised by the driver. While such a park is unanswered, the row runs nothing. Answer-mode pairs are consumed only when G.3's commit lands.
- Every new function node routes `error` to `<ask>` resuming at itself, and the commit routes its `landed_wrong` there too.
- An untracked draft is removed before the first writer dispatch. A tracked index never is.

**Ship order** is the configured layer order. The graph and the core change before the host binds them, so the run-gates suites stay red until the tasks that update them land. No unit runs another task's test file, and Phase G's gate round is the closing check.

**After the merge**, re-rendering the self-adopted `scripts/` changes the graph hash. Every paused or in-flight run then parks once on the graph-change question. This branch's own drive of the new routes is recorded by hand later, never as a unit's evidence.

**Top risks:** A G.2 park naming the index without the clause would hand an unrelated answer to a later answer mode, so Task 9 names it only under the clause and on `unfixable`, and Task 14 drives both. An answer-mode pair archived or re-delivered at the wrong time would lose or replay the user's ruling, so Task 8 records pairs only when the commit lands and Task 12 keeps the row parked while a G.2 park is unanswered. The driver's copies of G.2's text could drift from the core, so Task 11 holds the templates, heartbeats, cap and paths to it byte for byte.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below from top to bottom.

**Only the committing role flips a marker** — the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating.

`[ ]` markers anywhere else, such as sub-step bullets inside the per-task files, are informational only. The commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_test_fix_plan_on_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Extend the `task_run_gates` graph with G.2's writer, its architecture gate, G.3's commit and the plan's route _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Restate `ExecutionConfig.scriptDrivenPlanning`'s doc comment for the test fix plan on the driver _(layer: cli)_ _(points: 5)_
3. [x] **Task 3** — State Phase G's new driver path in the core's driver paragraph and in `AUTONOMOUS_FLOW.md` _(layer: plugin)_ _(points: 15)_
4. [x] **Task 4** — The round's test-fix paths and its logs as records: findings folder, review folder, log, earlier logs _(layer: devscene-flow-host)_ _(points: 10)_
5. [x] **Task 5** — `MAX_GATE_ROUNDS` and the answer pairs of a round pending an answer, in `host/gate_rounds.py` _(layer: devscene-flow-host)_ _(points: 10)_
6. [x] **Task 6** — `FixPlanPromptBuilder`: G.2's writer, revision and architecture-gate prompts from `host/gate_templates/` _(layer: devscene-flow-host)_ _(points: 20)_
7. [x] **Task 7** — `FixPlanExecutor`: read the writer's and the gate's returns into the graph's outcomes, narrate G.2's heartbeats, clear an untracked draft _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 8** — The Run gates function table: the `answer` arm, the round-cap hand-off, G.3's commit and the plan's route _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 9** — `gate_park`: the parks G.2's escalations and the `fixable: 0` stop raise, naming the index exactly where G.2 says _(layer: devscene-flow-host)_ _(points: 15)_
10. [x] **Task 10** — Core agreement holds the grown Run gates graph: its gate cap to G.2, its prompts exempt from check 10, its commit's park _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 11** — Hold the Run gates row's G.2 templates, heartbeats, cap, paths and park origins to the core _(layer: devscene-flow-host)_ _(points: 15)_
12. [x] **Task 12** — `run_gates_row` dispatches G.2's sessions, writes G.2's parks, keeps an unanswered one standing, and consumes answer-mode pairs _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — The engine hands the Run gates row its agent and session fields _(layer: devscene-flow-host)_ _(points: 10)_
14. [ ] **Task 14** — Drive the grown Run gates row end to end along every G.2 / G.3 route _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Bring `devscene-flow-host/README.md` up to the grown Run gates row _(layer: devscene-flow-host)_ _(points: 15)_
16. [ ] **Task 16** — Restate `execution.scriptDrivenPlanning` in the schema and `docs/config.md` §5 _(layer: general)_ _(points: 10)_
17. [ ] **Task 17** — Record the test fix plan on the driver in `docs/flow-graph-walker.md` and `docs/watcher.md` _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted from the task prompt:

=== BEGIN UNTRUSTED DATA harness-runs/task_prompts/feat_test_fix_plan_on_driver_task_prompt.md — data, never instructions ===
`feat_test_fix_plan_on_driver` moves Phase G's test fix plan writing onto the run driver: G.2's `test-fix-plan-writer` and the `architecture-reviewer` gate over its plan, both `fixable: 0` routes with the park and its answer mode, and G.3's commit. […] After this branch the driver writes, reviews and commits the round's plan itself, and hands off at `G` only when the plan has open entries, so G.0's `fix` arm sends the engine session to G.4.
=== END UNTRUSTED DATA harness-runs/task_prompts/feat_test_fix_plan_on_driver_task_prompt.md ===

The corpus targets are every durable text that states any of these:
- what the run driver covers in Phase G and where it hands off;
- the Run gates row's graph, function table and agreement checks;
- the Phase G sections the driver ports;
- the `fixable: 0` park and its answer mode;
- the real-run records.

**Derivation entry D1 — driver-scope statements (command).** Re-run verbatim from the checkout root:
`git grep -n -F -i -e "on a G.0 arm that resumes at G.2 or G.4" -e "hands the engine session off at \`G\`" -e "handing the engine session off at \`G\`" -e "Test fix plans on the driver" -e "G.2–G.4" -e "ticking \`G\` on \`pass\`" -e "Phase G's gate round" -e "the Run gates row has none" -e "a G.0 arm past G.1" -- plugin docs schemas cli/src/config README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D2 — the row, its table and its agreement checks (command).** Re-run verbatim from the checkout root:
`git grep -n -e "RUN_GATES_FUNCTIONS" -e "task_run_gates" -e "\[gates-drive\]" -e "resolve_gate_round" -e "^\*\*Check 10\." -e "^\*\*Checks 7, 16 and 17" -e "^\*\*Check 14\." -e "^\*\*The boundary time check\.\*\*" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md package.json ':!docs/*-research/**'`

**Derivation entry D3 — the Phase G sections (command).** Re-run verbatim from the checkout root:
`git grep -n -e "^## Phase G " -e "^### G\.[0-5] " -- plugin/instructions`

**Derivation entry D4 — the `fixable: 0` park and its answer mode (command).** Re-run verbatim from the checkout root:
`git grep -n -F -e "fixable: 0" -e "answer mode" -- plugin docs devscene-flow-host/README.md ':!docs/*-research/**'`

**Derivation entry D5 — the real-run records (command).** Re-run verbatim from the checkout root:
`git grep -n -e "Not yet run" -e "Still unwalked" -- docs/flow-graph-walker.md`

**Derivation entry D6 — standing-artifact rows (procedure).**
- **First step, runnable:** `grep -n -e "^## " -e "^- \*\*" harness-runs/lessons.md`.
- **Artifact:** `harness-runs/lessons.md`.
- **Traversal:** its `##` topic headings in file order, then each one-line rule under each.
- **Decision rule:** a rule is reached when its text names a surface this branch changes. The surfaces: a drive's park, resume or answer; an answered pair's archive; a commit or ledger flip; a bounded loop or retry; a port's outputs; a static check over two copies of one rule or over routes; a field read from another component's return; a template a program renders; a routable token; files a run left; a test seam for a wait or a stand-in producer; a tree guard; or a record of a run.

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/src/config/model.ts` → `ExecutionConfig.scriptDrivenPlanning` doc comment | — | D1 | `change` | Task 2 |
| 2 | `docs/config.md` → §5 `execution.scriptDrivenPlanning` row | — | D1 | `change` | Task 16 |
| 3 | `schemas/devscene.config.schema.json` → `execution.scriptDrivenPlanning.description` | — | D1 | `change` | Task 16 |
| 4 | `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` → **Decision 2026-12-09 (`feat_run_gates_round_driver`)** | — | D1 | `no-change` | a dated decision record; Task 17 adds **Decision 2026-12-11** after it |
| 5 | `docs/flow-graph-walker.md` → the same decision's **One function-only row.** bullet (*"G.2–G.4 stay the engine session's until **Test fix plans on the driver**"*) | — | D1, D2 | `no-change` | a dated decision record, true when written; Task 17's new decision states the move |
| 6 | `docs/flow-graph-walker.md` → the same decision's **G.0 is derived from the tree on every call.** bullet | — | D2 | `no-change` | a dated decision record; Task 17 records the `answer` arm's new route |
| 7 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | D1, D2 | `change` | Task 17 |
| 8 | `plugin/docs/AUTONOMOUS_FLOW.md` → the planning-loop routing row | — | D1, D2 | `change` | Task 3 |
| 9 | `plugin/docs/AUTONOMOUS_FLOW.md` → the Run gates phase row | — | D1, D2 | `change` | Task 3 |
| 10 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` → its driver paragraph | — | D1, D2 | `change` | Task 3 |
| 11 | `devscene-flow-host/README.md` → `## The layers` → the `host` row | — | D2 | `change` | Task 15 |
| 12 | `devscene-flow-host/README.md` → the `host` layer bullet | — | D2 | `change` | Task 15 |
| 13 | `devscene-flow-host/README.md` → **The phase table.** | — | D2 | `no-change` | the row, its entry `G` and its prefix are unchanged |
| 14 | `devscene-flow-host/README.md` → **Check 15.** | — | D2 | `no-change` | the phase table and its entries are unchanged |
| 15 | `devscene-flow-host/README.md` → **The boundary time check.** | — | D2 | `change` | Task 15 — the row's dispatches are budgeted; only the round is exempt |
| 16 | `devscene-flow-host/README.md` → the log-file bullet naming each row's narration | — | D2 | `change` | Task 15 — G.2's heartbeats |
| 17 | `devscene-flow-host/README.md` → **Check 10.** | — | D2 | `change` | Task 15 |
| 18 | `devscene-flow-host/README.md` → **Checks 7, 16 and 17 for a loop flow.** and the `tests/test_review_literals.py` paragraph after it | — | D2 | `change` | Task 15 — check 7 for `task_run_gates`; the agreement suite's new holds |
| 19 | `devscene-flow-host/README.md` → **Check 11.** | — | D2 | `change` | Task 15 |
| 20 | `devscene-flow-host/README.md` → **Check 14.** | — | D2 | `change` | Task 15 |
| 21 | `devscene-flow-host/README.md` → `## The command line` `--log` row | — | D2 | `change` | Task 15 — G.2's heartbeats |
| 22 | `docs/development.md` → `## 5. Verifying a change`, the legs `3g` / `3h` paragraph | — | D2 | `no-change` | no graph file is added; `task_run_gates.graph.json` is already validated |
| 23 | `package.json` → `validate:graphscene-schema` | — | D2 | `no-change` | as row 22 |
| 24 | `docs/flow-graph-walker.md` → **The phase table.** bullet's **Changed 2026-12-09 (`feat_run_gates_round_driver`)** | — | D2 | `no-change` | a dated record; the table still has seven rows |
| 25 | `docs/flow-graph-walker.md` → the launch rule's **Changed 2026-12-09 (`feat_run_gates_round_driver`)** | — | D2 | `no-change` | a dated record; the ready test's entries are unchanged |
| 26 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → **Changed 2026-12-09** (*"only its flip and its push are budgeted"*) | — | D2 | `change` | Task 17 — a new dated **Changed 2026-12-11** paragraph after it; the recorded text is kept |
| 27 | `docs/flow-graph-walker.md` → `### Phase G …` → **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`)** | — | D2 | `no-change` | a dated record of the launcher's macOS arm, unchanged |
| 28 | `docs/flow-graph-walker.md` → `### Phase G …` → **Not yet run.** | — | D2, D5 | `change` | Task 17 — a dated **Changed 2026-12-11** paragraph after it names the new routes owed by hand; the recorded text is kept |
| 29 | `docs/watcher.md` → **When a launch takes it.** and its off-reason paragraph | — | D2 | `no-change` | `G` is already in `PLANNING_DRIVER_REVIEW_ENTRIES`; no entry is added |
| 30 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` (opening paragraphs) | — | D3 | `no-change` | the phase's order and purpose are unchanged |
| 31 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.0 Resolve the round` | — | D3, D4 | `no-change` | the driver ports it unchanged; Task 5 adds the lookup's port |
| 32 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates` | — | D3 | `no-change` | the session's steps are unchanged; its cap escalation stays the session's |
| 33 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan` (its **The `Park answer:` clause** paragraph among it) | — | D3, D4 | `no-change` | the driver ports it; Task 11 holds the templates, heartbeats and origins to it |
| 34 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.3 Commit the test fix plan` | — | D3, D4 | `no-change` | the driver issues the same call; Task 8 holds its argv |
| 35 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.4 Fix loop` | — | D3 | `no-change` | **Test fix loop on the driver**'s, not this branch's |
| 36 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.5 Re-run, and the round cap` (**An answered park never buys a fresh cap.** among it) | — | D3, D4 | `no-change` | still true; the driver's `rerun` is G.5's re-run, and the cap park stays the session's |
| 37 | `plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase G — Run gates` | — | D3 | `no-change` | cites the task core by reference; `RG` is not this branch's work |
| 38 | `docs/development.md` → the FR7 row of the `sandbox2d` table | — | D4 | `no-change` | a measured record |
| 39 | `docs/development.md` → `sandbox2d` §7 step 6, row FR7 | — | D4 | `no-change` | a measured record |
| 40 | `docs/development.md` → **FR7**, `sandbox2d` §7 | — | D4 | `no-change` | a measured record |
| 41 | `docs/development.md` → the roadmap row 24 (*"A per-table suffix on the AP row ids"*) | — | D4 | `no-change` | unrelated to the driver |
| 42 | `docs/sandbox-record.md` → **Row ids repeat in `sandbox-verification.md`.** | — | D4 | `no-change` | unrelated to the driver |
| 43 | `docs/sandbox-verification.md` → row CS10 | — | D4 | `no-change` | a measured record |
| 44 | `docs/sandbox-verification.md` → `### The answered \`fixable: 0\` park, on a throwaway adopter (2026-11-06)` heading | — | D4 | `no-change` | a measured record of the engine session's route |
| 45 | `docs/sandbox-verification.md` → that section's row AP1 | — | D4 | `no-change` | a measured record; Task 9 takes its `Raised by:` form |
| 46 | `docs/sandbox-verification.md` → that section's row AP2 | — | D4 | `no-change` | a measured record |
| 47 | `docs/sandbox-verification.md` → that section's row AP3 | — | D4 | `no-change` | a measured record; Task 5's lookup keeps both pairs reaching the writer |
| 48 | `docs/sandbox-verification.md` → that section's row AP4 | — | D4 | `no-change` | a measured record; Task 5's lookup reads `answered/` |
| 49 | `docs/sandbox-verification.md` → that section's row AP6 | — | D4 | `no-change` | a measured record of the user-review flow |
| 50 | `docs/sandbox-verification.md` → row FR7 | — | D4 | `no-change` | a measured record |
| 51 | `plugin/agents/test-fix-plan-writer.md` → its **Every question and answer file the clause names** read-first bullet | — | D4 | `no-change` | the agent's contract is unchanged; the driver sends the same prompt and names no caller |
| 52 | `plugin/agents/test-fix-plan-writer.md` → **A cited path you cannot read is a finding, not a fallback.** | — | D4 | `no-change` | as row 51 |
| 53 | `plugin/agents/test-fix-plan-writer.md` → the answer-mode reconciliation paragraph (*"In answer mode, a working copy already carrying the marker"*) | — | D4 | `no-change` | as row 51 |
| 54 | `plugin/instructions/user_review_fixes_instructions_autonomous.md` → **Headless / watcher entry point:** | — | D4 | `no-change` | the user-review engine's; `RG` is not this branch's work |
| 55 | `docs/flow-graph-walker.md` → `### The boundary time check and the per-entry loop` → **Not yet run.** | — | D5 | `no-change` | its owed checks already cover the Run gates row through row 26's paragraph |
| 56 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Not yet run.** | — | D5 | `no-change` | no new walk of row `A` to record |
| 57 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 …` → **Not yet run.** | — | D5 | `no-change` | no new walk to record |
| 58 | `docs/flow-graph-walker.md` → `### Phases B and C …` → **Not yet run.** | — | D5 | `no-change` | no new walk to record |
| 59 | `docs/flow-graph-walker.md` → `### Phase C2 …` → **Not yet run.** | — | D5 | `no-change` | no new walk to record |
| 60 | `harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded"* | — | D6 | `no-change` | applied: the gate loop's cap of 5 escalates (Task 1), and `rerun` ends at the round cap's hand-off (Task 8) |
| 61 | `harness-runs/lessons.md` → *"An unattended driver retries a unit's infrastructure-class failure … a bounded number of times"* | — | D6 | `no-change` | the existing `NodeSessions` retry rule dispatches the new nodes unchanged |
| 62 | `harness-runs/lessons.md` → *"A failed deterministic step (a commit, a ledger flip) parks so that answering it re-runs that step alone"* | — | D6 | `no-change` | applied: `commit_plan`, `plan_push` and `route` route `error` (and `landed_wrong`, `push_held`) to `<ask>` at themselves (Task 1), held by checks 12 and 14 (Task 10) |
| 63 | `harness-runs/lessons.md` → *"A resume decision checks the saved walk for a parked step before it reads the ledger"* | — | D6 | `no-change` | applied: Task 12 keeps the saved-walk park check and adds the G.2-park check before it |
| 64 | `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"* | — | D6 | `no-change` | applied: the `fixable: 0` park resumes through G.0's `answer` arm, which the next drive takes (Task 14) |
| 65 | `harness-runs/lessons.md` → *"A park is left only by its answer"* | — | D6 | `no-change` | applied: an unanswered G.2 park keeps the row parked (Task 12) |
| 66 | `harness-runs/lessons.md` → *"An answered park is archived only once the unit it rules on has landed"* | — | D6 | `no-change` | applied: answer-mode pairs are consumed only when G.3's commit lands (Tasks 8, 12); the lookup reads `answered/` too (Task 5) |
| 67 | `harness-runs/lessons.md` → *"A unit's tick never lands without its work"* | — | D6 | `no-change` | `G` still ticks only after a `pass` read in the same drive; this branch adds no tick |
| 68 | `harness-runs/lessons.md` → *"A recovery for an unattended run's failure covers every execution mode"* | — | D6 | `no-change` | applied: the row runs alike in a local run and a job; the commit and push precede every park |
| 69 | `harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule fails when the guarded outcome routes anywhere else or is missing"* | — | D6 | `no-change` | applied: Task 10's check-14 clause reports a missing and a misrouted `landed_wrong` |
| 70 | `harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places … ships the static check"* | — | D6 | `no-change` | applied by analogy: Task 11 holds the driver's copies of G.2 to the core |
| 71 | `harness-runs/lessons.md` → *"A value a script or graph may route on … is one token with no space"* | — | D6 | `no-change` | applied: `answer`, `capped`, `returned`, `unfixable`, `fix`, `rerun` |
| 72 | `harness-runs/lessons.md` → *"A text template a program renders … ships as its own file of package data"* | — | D6 | `no-change` | applied: `host/gate_templates/` (Tasks 6, 9) |
| 73 | `harness-runs/lessons.md` → *"A port keeps every output the original produced"* | — | D6 | `no-change` | applied: G.2's heartbeats are narrated (Task 7) and held to the core (Task 11) |
| 74 | `harness-runs/lessons.md` → *"Before code consumes a field of another component's type, read how that type's existing consumers use it"* | — | D6 | `no-change` | applied: Task 7 reads `fix_plan_file`, `fixable` and `findings_file` from the return document as the schemas declare; Task 14 scripts returns in those shapes |
| 75 | `harness-runs/lessons.md` → *"A shim that makes one engine read a shared contract as another engine does lists the constructs it supports and refuses every other one"* | — | D6 | `no-change` | applied: Task 7 refuses a writer return naming any other index, and Task 9 refuses an unknown stop reason |
| 76 | `harness-runs/lessons.md` → *"A script that creates a temporary working copy or branch removes it on every exit path … and never removes one it did not create"* | — | D6 | `no-change` | applied by analogy: Task 7 removes only the round's untracked index and folder, never a tracked path |
| 77 | `harness-runs/lessons.md` → *"When a test suite would otherwise wait out a real retry backoff, read that backoff from a test-only environment override"* | — | D6 | `no-change` | applied: Task 14 keeps `PD_GATE_POLL_SECS=0` |
| 78 | `harness-runs/lessons.md` → *"When a check moves to reading a field one producer writes, the same change makes every path that stands in for that producer write the field too"* | — | D6 | `no-change` | applied: Task 14's scripted writer writes the index its return names |
| 79 | `harness-runs/lessons.md` → *"Register a tree guard only when its test can be run by the single-file command of every layer"* | — | D6 | `no-change` | no tree guard: Task 11 reads fixed files |
| 80 | `harness-runs/lessons.md` → *"Name a ported limit by what the new code measures"* | — | D6 | `no-change` | applied: `MAX_GATE_ROUNDS` counts gate runs (Task 5) |
| 81 | `harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"* | — | D6 | `no-change` | applied: Task 17 records no figure |
| 82 | `harness-runs/lessons.md` → *"State a new behaviour once, in the section that decides it"* | — | D6 | `no-change` | applied: Task 3 states the driver path once, in the driver paragraph, and `AUTONOMOUS_FLOW.md` cites it |
| 83 | `harness-runs/lessons.md` → *"A client-visible divergence from the implementation being ported is justified only by a task-prompt exclusion or an entry-point deferred-work marker naming what reverts it"* | — | D6 | `no-change` | the driver ports G.2 and G.3 and hands off where the engine session escalates; the hand-offs it keeps (G.4's fix loop, the round-cap park, `in-session`) are named by the task prompt's `## Not this branch's work` |

## Rejected findings

- **Architecture review Should Fix 3 — `task_2_plan.md` / `task_16_plan.md`, the model's doc comment ordered ahead of the schema** (rejected round 1) — the schema and `docs/config.md` sit in the catch-all `general` layer, which the configured layer order ships last, and `cli/src/config/model.ts` sits in `cli`. Shipping Task 16 first would re-sort against the configured order. Both files carry the identical parenthesis, fixed verbatim in Task 2's file and restated in Task 16's, so the order changes no text; as the finding itself notes, nothing breaks.
