`feat_phase_a_implementation` moves Phase A, task implementation, onto the run driver. The unit loop row `A` over the story index becomes a graph the driver walks, so a headless run implements its tasks with no orchestrator session. The engine session then starts at Phase A1.5. This is the item **Phase A, task implementation (`A`)** in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*). It is the first shipped graph to walk the per-entry loop that `feat_entry_loops_budget_stop` (merged as *Feat entry loops budget stop*) built, and every later unit-loop row copies what it settles.

**Copy into each issue** (from the run-phases plan):
- **What the phase keeps from the orchestrator:** the STOP / `AUTONOMOUS_STOP` checks, heartbeat lines, the `<escalate>` park, the PAUSE protocol and self-pause on overload (`autonomous_pause_and_ledger.md` §2), its ledger flip, and the clean-tree commit points (`plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`).
- **What a new graph or engine row lands with:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`. A new engine row changes the graph hash, so after its merge and re-render every paused or in-flight run parks once on the graph-change question.

## Decided

- **Phase A is the unit loop row `A` over the story index, with `<per_unit_review>` off** (Override F, unchanged). The dispositioned outcome and the already-passing close route as the canonical loop routes them.
- **One dispatch per node; the work and its tick land in one commit** (decided 2026-12-01).
- **No parallel sets** (decided 2026-12-05): Phase A stays sequential until the waves feature.
- **Stops only at a clean boundary** (decided 2026-12-01). PAUSE and the time check fall at `pick`; a crash or kill re-runs the interrupted unit, meaning that one readiness entry with all its layers. Units already committed stay done.
- **`context_notes:` on the driver path is the answered escalation, and nothing else** (decided 2026-12-07). When a unit's escalation park is answered, the question file and its answer go verbatim, between untrusted-data markers, on that unit's next implementer dispatch. The pair is reported as consumed so the watcher archives it. Two other routes the research proposed are not built: standing rulings appended to the story index's `## Context`, and implementers reading ticked siblings' `**Deviations from plan:**`. An implementer's context stays its detail file.
- **Ask-vs-assume moves into `layer-implementer`** (decided 2026-12-07). The implementer applies the policy now at `task_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`. A low-stakes, reversible gap is assumed and recorded; `blocker` is returned only for high-stakes, irreversible or security choices. The driver parks on every blocker; it has no judgement to apply.
- **Assumptions are recorded in the per-task file and reviewed at branch level** (decided 2026-12-07). Each assumption is its own `**Assumption:**` line under the per-task file's `**Deviations from plan:**`, never in the story index. `branch-reviewer` and `skeptic-reviewer` read every such line across `<state_dir>/task_plans/<branch>/` and judge each against the diff, without reading whole per-task files.

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **What to wire** (all on `dev`): the canonical block `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document(review=False, already_passing_closes=…)`, copied into a new `cli/templates/scripts/flows/<flow>.graph.json` (GraphScene has no include). Then a `PHASE_TABLES` row in `host/phases.py`, which today holds only `PLANNING_PHASE`, and a `_ROW_RUNNERS` adapter in `host/engine_run.py` over `host/loop_run.py` → `run_entry_loop` and `host/loop_exits.py` → `act_on_loop_exit`.
- **Row resolution.** `run_engine` asks `planning_resolved` of every row (`host/engine_run.py:209`). That predicate reads the P1–P3 marks only, so a loop row needs its own resolution, perhaps `host/loop_entry.py` → `loop_resolved` plus the `A` ledger entry.
- **The `A` ledger flip.** The canonical loop's `pick` `done` ends at the terminal and flips nothing. Planning flips through `flip_ledger` (`host/planning_functions.py`) and lands P3 in the task-plan commit. Something must tick `A` once every story-index entry is `[x]`, and it must survive a resume that finds the index all `[x]` (`decide_loop_entry` → `LoopDone`).
- **Answer delivery.** Today an answered escalation sends the walk back to `pick` with the same prompt (`host/loop_entry.py`; `host/loop_prompts.py:44` → *Deliberately not covered*). The park names its origin node and the unit (`loop_exits.py` → `LOOP_ESCALATION_TITLE`). The user-review fork's resume rule is the precedent: *"append each question file and its answer to the next dispatch prompt"* (`user_review_fixes_instructions_autonomous.md` → *On resume*). `loop_run.py` says *"Archiving answered pairs: no loop row consumes one here"*, so the `consumed:` report is new for a loop row. The setup row's screen covers every clarification answer at every launch.
- **Ask-vs-assume, and its citers.** `mode_contract.md` lists `## Ask-vs-assume policy` as a single-owner anchor cited by the other autonomous forks. `plan_orchestration_instructions_autonomous.md` → `### <escalate> — the clarification reroute` applies it before a park. Decide where the implementer's copy points and what the session path keeps. `layer-implementer.md:134` (plan-deviation handling) is where the `**Assumption:**` line would sit.
- **Reviewers.** `branch-reviewer.md:91` and `skeptic-reviewer.md:96` open a per-task file only where a unit's intended purpose is unclear. A grep over `task_plans/<branch>/` for the `**Assumption:**` line keeps their context small. Today only 15 lines across the last 20 branches mention an assumption, but there are 119 deviation blocks.
- **Hand-off.** After the row, the watcher reads `next: A1.5`, and the engine session finds its starting entry from the ledger. Core Phase A already runs *"including on entry, when they already all are"* (`plan_orchestration_instructions_core.md` → Phase A). With `execution.scriptDrivenPlanning` off, the engine session still runs Phase A itself.
- **Time check.** `UnitBoundary` budgets a unit as its layer count × `DISPATCH_SECONDS`, doubled only for a row with a findings folder (row `A` has none), plus `CALL_SECONDS` (`host/entry_loop.py`).
- **Graph hash.** The new graph joins the hash, so in-flight runs park once on the graph-change question after the merge and re-render.
- **Left open by `feat_entry_loops_budget_stop`'s fix round:** nothing tests that a unit redone after a `no_work` refusal keeps its `dispositioned:` note. `docs/flow-graph-walker.md` says "a resumed commit" where the behaviour is "every commit".
- **Owed real-run checks, the first a shipped graph can run** (from `feat_entry_loops_budget_stop`, `docs/flow-graph-walker.md` → *Not yet run*):
  - a GitHub job whose remaining time does not fit the next unit stops before it with `stopped: budget`, and the chained job resumes at that unit;
  - a local run is never stopped by the time check;
  - a unit killed between two layer implementers re-runs whole on the next drive, with no leftover files.

## Not this branch's work

- **Every other unit-loop row** (`A1.5.3`, `A2.3`, `C`, `C2.4`, `E.3`, `G.4`, `UR-A`): their own items in the run-phases plan. `UR-A` reuses this branch's answer delivery and runs per-unit review.
- **Putting the branch review on a graph** (Phase B): its own item. This branch only changes what `branch-reviewer` and `skeptic-reviewer` read.
- **Listing assumptions in the Done summary**: the item *Completion check, `D` flip and Done summary*.
- **Parallel sets**: the waves feature.
- **The held push with no walk left, and the setup row's unpushed commits**: *No orchestrator session left*.

