# Story: Test fix plan writing on the driver (G.2, G.3)

## Context

This branch moves Phase G's test fix plan writing onto the run driver. Today `task_run_gates` walks only G.0, G.1 and the `pass` tick, and hands the engine session off at `G` on every `fail` and on G.0's `answer` and `fix` arms. After it, the driver dispatches `test-fix-plan-writer`, runs the `architecture-reviewer` gate over the plan under its cap of 5, commits the plan as G.3 does, and raises the `fixable: 0` park itself, in both modes, including answer mode. It still hands off at `G` in three cases: when the committed plan has open entries (G.0's `fix` arm, so the engine session enters at G.4), on the launcher's `in-session`, and on a `fail` at `MAX_GATE_ROUNDS` or later (the round-cap seam the task prompt decides). After G.3 the graph returns to `resolve`, so G.0 re-derives the round from the tree. A `fixable: 0` plan written under the `Park answer:` clause is complete, so the next round's gates run on the driver. G.5's re-run therefore lands here. The fix loop itself is the next item, **Test fix loop on the driver**.

Binding on every task: no record of the round is carried in memory, and every value comes from the tree through `resolve_gate_round`. The gate round's launch, wait and end are not touched. Every new host module states its rule and what it leaves out in its docstring. Every text the driver renders is a package-data template, never string literals joined in code (`harness-runs/lessons.md` → *Code structure*). A pair delivered to the writer is consumed only once G.3's commit lands, and is held on a park before that. No task edits `scripts/flows/`: the self-adopted copy is re-rendered after merge, and every paused or in-flight run then parks once on the graph-change question.

The writer's refused `printenv HOME` (a lead in the task prompt) is a refusal by the permission profile. The same refusal appears in engine-session runs (`harness-runs/improvement_observations/feat_setup_ledger.md`), so moving the dispatch does not change it. It is recorded as owed, not fixed here.

**Ship-order exception:** the `plugin` task ships before the `cli` tasks. The graph's `promptSource` values cut fenced blocks from headings the plugin task creates, so that heading text is the contract the graph consumes.

**Top risks:** The likeliest failure is a mismatch between the core's G.2 headings and the graph's `promptSource` values or block counts, which would make every drive refuse at construction. Task 1 fixes the headings, Task 4's builder refuses a wrong count, and Task 9 holds the graph, the heartbeats and the park routes to the core. The second risk is a pair the answer re-dispatch consumes too early, or one it never consumes, which would strand a park or re-ask it. Task 7 consumes a pair only after the commit lands, and Task 8 holds it on a park. The third is an unanswered park that re-runs the gates on relaunch. Task 7's still-parked rule guards it, and Task 10 drives every route end to end.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_driver_test_fix_plan/task_<K>_plan.md`. Entries ship in the configured layer order, with the catch-all layer last, except for the ship-order exception stated in `## Context`.

1. [x] **Task 1** — Split the core's G.2 into three prompt headings, state the `fixable: 0` park's routes, and rewrite the Phase G driver paragraph _(layer: plugin)_ _(points: 15)_
2. [x] **Task 13** — Read the test fix plan's revision prompt from `### G.2.2` in `run-gates-park-answer.test.mjs` _(layer: cli)_ _(points: 5)_
3. [x] **Task 2** — Extend `task_run_gates.graph.json` with the writer, the architecture gate, the G.3 commit and its parks _(layer: cli)_ _(points: 10)_
4. [x] **Task 3** — Derive the round's paths, answer pairs and `MAX_GATE_ROUNDS` from the tree _(layer: devscene-flow-host)_ _(points: 15)_
5. [x] **Task 4** — Add `host/gates_dispatch.py`: the G.2 prompt builder and the executor over the writer and gate returns _(layer: devscene-flow-host)_ _(points: 20)_
6. [x] **Task 5** — Add `host/gates_parks.py` and its templates: the driver's Phase G park texts _(layer: devscene-flow-host)_ _(points: 15)_
7. [x] **Task 6** — Give `RunGatesFunctions` the `answer` arm, the round-cap seam and `commit_test_fix_plan` _(layer: devscene-flow-host)_ _(points: 20)_
8. [x] **Task 7** — Run the gates row's dispatches, parks and answer pairs in `run_gates_row` _(layer: devscene-flow-host)_ _(points: 20)_
9. [x] **Task 8** — Hand the gates row the agent CLI fields and hold its pending answer pairs in `run_engine` _(layer: devscene-flow-host)_ _(points: 10)_
10. [x] **Task 9** — Hold the gates graph to the core: checks 7 and 14, heartbeats, routes, cap and Setup paths _(layer: devscene-flow-host)_ _(points: 15)_
11. [x] **Task 10** — Drive G.2 and G.3 end to end with a fake `claude` and launcher _(layer: devscene-flow-host)_ _(points: 15)_
12. [x] **Task 11** — Record the G.2–G.3 decisions and the real-run walks of rows G and C2 in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 20)_
13. [x] **Task 12** — Correct `docs/watcher.md`'s sentence that the Run gates row has no dispatch node _(layer: general)_ _(points: 5)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The driver paragraph of `## Phase G — Run gates` and `plugin/docs/AUTONOMOUS_FLOW.md`'s Run gates row describe the hand-offs that change."*

**Derivation entry — corpus files (command).** Re-run verbatim from the repository root:
`git grep -nE 'resumes at G\.2|at G\.2 or G\.4|(hands?|handing) the engine session off at .G.|hand(s|ed)? off at .G.|G\.2.G\.4 stay|Test fix plans on the driver|Run gates row has none|function-only row|has no dispatch node' -- plugin docs devscene-flow-host/README.md README.md ARCHITECTURE.md`

**Derivation entry — real-run record paragraphs (procedure).** **Artifact:** `docs/flow-graph-walker.md`. **Traversal:** under `## 5. The two drivers`, the subsections `### Phase C2 — the skeptic review row` and `### Phase G — the Run gates row`, each paragraph in file order. **Decision rule:** a paragraph is reached when it opens with `**Not yet run.**`.

**Derivation entry — citers of the moved G.2 text (command).** Task 1 moves `### G.2`'s architecture-gate and revision text under two new headings. Re-run verbatim from the repository root:
`git grep -nE 'The architecture gate|G\.2 Write and review' -- plugin docs devscene-flow-host/README.md README.md ARCHITECTURE.md`

**Closure invariant:** every site any derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence (what the derivation matched) | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, the paragraph opening "On the opt-in script-driven planning path the run driver" | — | corpus-files command entry, `hands the engine session off at \`G\`` | `change` | Task 1 |
| 2 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.5 Re-run, and the round cap` → **An answered park never buys a fresh cap.** | — | corpus-files command entry, `resumes at G.2` | `no-change` | It states G.0's arms and the cap, which hold whichever runner walks G.2. The driver now resumes at G.2 itself, and the sentence does not say who runs it. |
| 3 | `plugin/docs/AUTONOMOUS_FLOW.md`, the table row opening "Run gates phase — the Run gates wrapper" | — | corpus-files command entry, `handing the engine session off at \`G\`` | `change` | Task 1 |
| 4 | `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` → **Decision 2026-12-09** paragraph | — | corpus-files command entry, `hands the engine session off` | `no-change` | A dated decision record of what held when it was decided. Task 11 adds a dated **Changed** entry after it, as the section's 2026-12-10 entry does. |
| 5 | same section → the **One function-only row.** bullet | — | corpus-files command entry, `function-only row` | `no-change` | Same decision record as row 4; superseded by Task 11's **Changed** entry. |
| 6 | same section → the **G.0 is derived from the tree on every call.** bullet | — | corpus-files command entry, `hand off at \`G\`` | `no-change` | Same decision record as row 4; superseded by Task 11's **Changed** entry. |
| 7 | same section → the **Every route but `pass` hands off at `G`.** bullet | — | corpus-files command entry, `hands off at \`G\`` | `no-change` | Same decision record as row 4; superseded by Task 11's **Changed** entry. |
| 8 | `docs/sandbox-verification.md`, row `AP1` ("A code-change answer resumes at G.2 for the same round") | — | corpus-files command entry, `resumes at G.2`; citers command entry, `The architecture gate passed` | `no-change` | A measured record of an engine-session run. Editing it would falsify the record. |
| 9 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** ("the Run gates row has none") | — | corpus-files command entry, `Run gates row has none` | `change` | Task 12 |
| 10 | `devscene-flow-host/README.md` → **Check 11.** ("That graph has no dispatch node, so checks 6, 7 and 10 compare nothing for it") | — | corpus-files command entry, `has no dispatch node` | `change` | Task 9 |
| 11 | `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row` → **Not yet run.** | — | procedure entry | `change` | Task 11 |
| 12 | `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` → **Not yet run.** | — | procedure entry | `change` | Task 11 |
| 13 | `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.2 Write and review the test fix plan`, its heading and its **The architecture gate.** paragraph | — | citers command entry, `G.2 Write and review` and `The architecture gate` | `change` | Task 1: the split into `### G.2`, `### G.2.1` and `### G.2.2` |
| 14 | `plugin/agents/architecture-reviewer.md` → **(c) Insertion point 4 — test fix plan.** ("Dispatched by … → `### G.2 Write and review the test fix plan`") | — | citers command entry, `G.2 Write and review` | `change` | Task 1: repointed to `### G.2.1 Architecture gate over the test fix plan` |
| 15 | `docs/work-report-research/architecture-reviewer.md`, table row `4` ("`### G.2` \"The architecture gate\" (:594–610)") | — | citers command entry, `The architecture gate` | `no-change` | A dated research record that carries line coordinates from when it was written. Repointing it to a heading that did not exist then would rewrite the record. |
| 16 | `plugin/commands/branch-start-plan-semi-autonomous.md`, the paragraph opening "This is the **semi-autonomous** variant" ("The architecture gate and the structural `task-plan-reviewer` review") | — | citers command entry, `The architecture gate` | `no-change` | It names the task-plan architecture gate, not Phase G's, so the G.2 split does not touch it. |
