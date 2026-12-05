`feat_entry_loops_budget_stop` builds two things the unit-loop phases need before Phase A moves onto a graph:

- **Per-entry loops:** the sequential loop over a readiness index that every unit-loop row walks. It takes the first `[ ]` entry, dispatches its implementer (one per layer for a multi-layer entry), commits the work with its tick, and repeats.
- **The boundary time check:** before a node or a whole unit starts, the driver weighs it against the job's remaining time and stops cleanly at the boundary when it does not fit. This is a new budget stop kind for the watcher.

It is the item **Per-entry loops and the boundary time check** in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*). Phase A is its first user, and it is built just before Phase A.

## Decided

- **No run-time-sized parallel sets here** (decided 2026-12-05). GraphScene's `each` members, the `exclusive` resource rule, the per-member resume rule and the walk-format bump they need wait for the waves feature (`ROADMAP.md` → *Parallel dispatch in waves*). That feature comes after *Contract-first task plans*, which decides whether plans have enough independent tasks for waves to pay. Nothing needs a parallel set today:
  - Phase A stays sequential.
  - QA is seeded `[-]` in every headless run, and terminal flows run one `qa-tester` at a time.
  - Whether each test can have its own browser is unverified.
- **Per-entry loops need no new GraphScene construct** (decided 2026-12-05, from `docs/run-phases-graph-research/05-runtime-sized-sets.md` → §3.1, *Proposed decision*). A loop is an ordinary capped cycle of nodes over the index.
- **Stops only at a clean boundary** (decided 2026-12-01, kept from `autonomous_pause_and_ledger.md`). A PAUSE or a time stop is honoured right after a commit node. Inside a unit (between its layer implementers, before its commit), the stop waits for the unit's commit, and the time check budgets the whole unit before the unit starts. Only a crash or a kill re-runs a unit.
- **The time-based self-pause stays as a backstop** (decided 2026-12-01): a node's duration cannot be known in advance.
- **One agent dispatch per node; the work and its tick land in one commit** (decided 2026-12-01).

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **The loop's shape** (`05-runtime-sized-sets.md` → §3.1): `pick` → `implement` → [`review`, capped at 5, where per-unit review is on] → `advance` → `commit` → `pick`.
  - The entry is the first `[ ]` entry of the index (`plugin/instructions/unit_loop_core.md` → step 1); none left ends the loop, including on first entry.
  - A `**Finding K**` or `**Test K**` entry may list several layers. They run bottom-up, taken from a counter, with one commit after the last.
  - The implementer's outcomes route as they do today: `implemented`, `prohibited` (the dispositioned route: skips review, still ticks), `already_passing` and `blocker`.
  - `pick` carries a progress guard, so an entry that never ticks cannot loop forever.
- **Built once, used by every row.** The loop is walked by rows `A`, `A1.5.3`, `A2.3`, `C`, `C2.4`, `E.3`, `G.4` and `UR-A`, and by the docs phase. Possibly the row, its index and its overrides (`<per_unit_review>`, the dispositioned and already-passing routes) are parameters, and each phase's own item only wires its row. The docs phase walks a list of targets, not an index; the research proposes writing that list with closed markers first.
- **`pause_requested` takes no argument today** (`graphscene/src/graphscene/model/run_control.py` → `RunSignals`; `devscene-flow-host/src/devscene_flow_host/host/run_control.py`). It needs the pending node(s), or the whole unit about to start. GraphScene stays provider-neutral and flow-neutral, so "a unit" and the budget figures are the host's.
- **Where the remaining time comes from.** `devscene-run.yml` sets `HARNESS_JOB_DEADLINE_EPOCH` (job start plus the step timeout) and a self-pause at 240 minutes on hosted runners. The self-pause is unset on self-hosted runners. A local watcher run has no deadline, so the check may never stop it.
- **What a node or unit may need.** The workflow's own measurement: 957 dispatches, longest 73 minutes, 95th percentile 15.5 minutes (`devscene-run.yml` → *THE SELF-PAUSE POINT, MEASURED*). Possibly a configured estimate per node kind, with a unit budgeted as its layer count times the implementer estimate plus its commit. Keep it simple: the backstop covers a wrong estimate.
- **The budget stop kind.** The watcher and `remote-run.sh` classify it apart from a PAUSE, and `remote-run.sh continue` chains a new job on it the way it does after a self-pause, still bounded by `DEVSCENE_MAX_CHAIN`.
- **A stop inside a unit.** A crash or kill before the unit's commit re-runs the whole unit, and that cost is accepted (`docs/run-phases-graph-research/README.md` → §6). The driver's restore to `HEAD` on the next drive should also clear untracked files an implementer left behind (`05-runtime-sized-sets.md` → §4, rule 1). Whether removing them is acceptable in a run copy is open.
- **What the phase keeps from the orchestrator:** the STOP / `AUTONOMOUS_STOP` checks, heartbeat lines, the `<escalate>` park, the PAUSE protocol and self-pause on overload (`autonomous_pause_and_ledger.md` §2), its ledger flip, and the clean-tree commit points (`plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`).
- **What a new graph or engine row lands with:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`. A new engine row changes the graph hash, so after its merge and re-render every paused or in-flight run parks once on the graph-change question.
- **Node sessions must not inherit the flow host's venv** (`host/agent_flags.py`).
- **Owed real-run checks:**
  - A GitHub job whose remaining time does not fit the next unit stops before it with the budget kind, and the chained job resumes at that unit.
  - A local run is never stopped by the time check.
  - A unit killed between two layer implementers re-runs whole on the next drive, with no leftover files.

## Not this branch's work

- **Phase A's own graph** and every other phase's row: their own items in the run-phases plan.
- **Parallel sets** (`each`, `exclusive`, member resume, a wave-end check routed to the task that owns the failing path): the waves feature. Its direction so far (2026-12-05) is one commit per wave after the join, with the ticks and the push, so that members are single implementer nodes and the commit needs no lock and no owned-path staging. The design leads are kept in the run-phases plan → *Not in scope here*.



