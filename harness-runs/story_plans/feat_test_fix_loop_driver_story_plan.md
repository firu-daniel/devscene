# Story: Test fix loop on the driver (G.4, G.5)

## Context

Today the run driver writes, reviews and commits a failed gate round's test fix plan, then hands Phase G to an engine session, which fixes the findings. It also hands over when the gates fail at the round cap, only for that session to raise a park. After this branch the driver carries Phase G through to a passing round or a park. It fixes each open finding of the committed plan, one commit per finding, runs the next round's gates, and raises the round-cap park itself. The one hand-off left at `G` is the launcher's `in-session` answer.

The fix loop is the per-entry loop the other phases already run, placed inside the existing Run gates graph. `G` is Phase G's only ledger entry, and an id sits in one row, so there is no second row.

Constraints that bind the whole story:

- The round, its plan and its open finding are read from the tree on every call, never carried in memory.
- An answer to a finding's park is reported consumed only once that finding's commit lands. Until then it is held.
- The other phases' loops keep their behaviour: there, an `already_passing` return still parks.
- Phase G of the user-review engine and the `in-session` hand-off are not touched.
- The graph-driven run phases are not released, so no fallback or migration is built for a run paused or parked before this change.
- The self-adopted copies under `scripts/` are not edited here. They are re-rendered after the merge, as for the earlier driver branches.

Tasks ship in the configured layer order, with the catch-all layer last. Between the graph's commit and the row runner's, the suites that drive the real graph do not pass. They are whole again before the branch's gates run.

**Top risks:** The likeliest failure is an answer reaching the wrong finding, because finding numbers repeat in every round; Task 3 gives a park a unit name that carries the round, and Task 11 proves it across two rounds. The second is a resume that repeats a committed fix, re-runs the gates or keeps half of an interrupted fix; Task 8 restores the run copy and re-enters from the tree. The third is a loop that never ends on an index its two readers disagree about, which Task 7 turns into a park.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. **Only the committing role flips a marker:** in every flow that runs the unit loop that is the commit step, `commit-on-branch.sh --unit`; in the supervised flow, which runs no unit loop, it is the orchestrator itself. No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else, such as sub-step bullets in the per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_test_fix_loop_driver/task_<K>_plan.md`.

1. [x] **Task 1** — Add the fix loop and the round-cap park to `task_run_gates.graph.json` _(layer: cli)_ _(points: 10)_
2. [x] **Task 2** — State the driver's fix loop and round-cap park in the Phase G prose _(layer: plugin)_ _(points: 10)_
3. [x] **Task 3** — Give a loop row its own park unit name and let `UnitAnswers` keep a commit node's escalation _(layer: devscene-flow-host)_ _(points: 15)_
4. [ ] **Task 4** — Add `host/fix_loop.py`: row `G.4` per round, its pieces and its boundary rule _(layer: devscene-flow-host)_ _(points: 20)_
5. [ ] **Task 5** — Add the round-cap park text to `host/gates_parks.py` _(layer: devscene-flow-host)_ _(points: 10)_
6. [ ] **Task 6** — Route the `implement` dispatch to the fix loop in `host/gates_dispatch.py` _(layer: devscene-flow-host)_ _(points: 10)_
7. [ ] **Task 7** — Give `RunGatesFunctions` the `fix` arm and the loop's three functions _(layer: devscene-flow-host)_ _(points: 15)_
8. [ ] **Task 8** — Drive the fix loop, its parks and its resume in `run_gates_row` _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Hold an unfinished finding's answer on a park in `run_engine` _(layer: devscene-flow-host)_ _(points: 10)_
10. [ ] **Task 10** — Hold the gates graph's fix loop to the canonical loop and the core _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Drive the fix loop and the round-cap park end to end _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Describe the fix loop in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
13. [ ] **Task 13** — Record the decisions and the macOS pass in `docs/flow-graph-walker.md` _(layer: general)_ _(points: 15)_
14. [ ] **Task 14** — Correct the hand-off text in the schema, `docs/config.md` and `docs/watcher.md` _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"After this branch, neither case needs an engine session."* and *"This branch records that, with no figure. The other owed checks stay owed."*

**Derivation entry — hand-off and coverage statements (command).** Re-run verbatim from the repository root:
`git grep -noE "hands? the engine session (off at|Phase G)|hands? off at .G.|open plan, .in-session|Phase G otherwise|at .G. after any other|and its test fix plan|G\.0's round and one gate round|implementer on the implementation row|on every other route|only on G\.0's|which binds .resolve_gate_round|Run gates row's being its test fix plan writer" -- plugin docs schemas devscene-flow-host/README.md README.md ARCHITECTURE.md`

**Derivation entry — the real-run record (procedure).** **Artifact:** `docs/flow-graph-walker.md`. **Traversal:** under `### Phase G — the Run gates row`, each paragraph in file order. **Decision rule:** a paragraph is reached when it opens with `**Not yet run.**`.

**Closure invariant:** every site either derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence (what the derivation matched) | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates`, the paragraph opening "On the opt-in script-driven planning path the run driver" | — | command entry, `hands the engine session off at`, `only on G.0's` | `change` | Task 2 |
| 2 | `plugin/docs/AUTONOMOUS_FLOW.md`, the table row opening "Routing of the planning loop" | — | command entry, `G.0's round and one gate round`, `hands the engine session off at` | `change` | Task 2 |
| 3 | `plugin/docs/AUTONOMOUS_FLOW.md`, the table row opening "Run gates phase — the Run gates wrapper" | — | command entry, `hands the engine session off at`, `open plan, \`in-session` | `change` | Task 2 |
| 4 | `devscene-flow-host/README.md`, the **phase table** paragraph ("`G` on every other route") | — | command entry, `on every other route` | `change` | Task 12 |
| 5 | `devscene-flow-host/README.md` → **Check 11.** | — | command entry, `which binds \`resolve_gate_round` | `change` | Task 12 |
| 6 | `schemas/devscene.config.schema.json` → `scriptDrivenPlanning` description | — | command entry, `and its test fix plan`, `Phase G otherwise` | `change` | Task 14 |
| 7 | `docs/config.md` → the `execution.scriptDrivenPlanning` row | — | command entry, `and its test fix plan`, `Phase G otherwise`, `hand the engine session Phase G` | `change` | Task 14 |
| 8 | `docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.** | — | command entry, `at \`G\` after any other`, `implementer on the implementation row`, `Run gates row's being its test fix plan writer` | `change` | Task 14 |
| 9 | `docs/flow-graph-walker.md` → `### Phase A — the implementation row` → **Decision 2026-12-07** | — | command entry, `hands the engine session off at` | `no-change` | Dated decision record; it states the hand-off after Phase A, which this branch does not change. |
| 10 | `docs/flow-graph-walker.md` → `### Phases A1.5 and A2 — the implemented-branch review rows` → **Decision 2026-12-07** | — | command entry, `hands the engine session off at` | `no-change` | Dated decision record about another row. |
| 11 | `docs/flow-graph-walker.md` → `### Phases B and C — the branch review row` → **Decision 2026-12-08** | — | command entry, `hands the engine session off at` | `no-change` | Dated decision record about another row. |
| 12 | `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row` → **Decision 2026-12-08** | — | command entry, `hands the engine session off at` | `no-change` | Dated decision record about another row. |
| 13 | `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` → **Decision 2026-12-09**, its **G.0 is derived from the tree on every call.** and **Every route but `pass` hands off at `G`.** bullets | — | command entry, `hands the engine session off at`, `hand off at \`G\`` | `no-change` | Dated decision record of what held that day; superseded by Task 13's **Changed** entry. |
| 14 | same section → **Changed 2026-12-11**, its **After G.3 the graph returns to `resolve`.** and **The round-cap seam.** bullets, and the line opening "The hand-off is now `D`" | — | command entry, `hands off at \`G\``, `only on G.0's` | `no-change` | Same kind of record; superseded by Task 13's **Changed** entry. |
| 15 | same section → **Not yet run.** | — | procedure entry | `change` | Task 13 |
