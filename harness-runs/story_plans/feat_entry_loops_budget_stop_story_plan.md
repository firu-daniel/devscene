# Story: Per-entry loops and the boundary time check

## Context

This branch builds two things the unit-loop phases need before Phase A moves onto a graph. It is the run-phases plan's item **Per-entry loops and the boundary time check**.

1. **The boundary time check.** Before a node starts — or, in a loop, before a whole unit starts — the run driver weighs it against the job's remaining time. When it does not fit, the driver stops cleanly at that boundary with a new stop kind, `stopped: budget`. The watcher records it as a `deadline` pause, and a job chains the next job on it, the way it chains after the hosted self-pause, still bounded by `DEVSCENE_MAX_CHAIN`.
2. **The per-entry loop.** This is the host machinery that every unit-loop row walks: it takes the first `[ ]` readiness entry, dispatches `layer-implementer` once per layer (bottom-up, from a counter), optionally runs `layer-reviewer`, commits the work with its tick in one unit commit, pushes, and repeats. It is built once, with the row (`A`, `C`, `G.4` …) as a parameter. Each phase's own item then supplies its graph, its phase-table row and its `_ROW_RUNNERS` adapter.

**Decided by the task prompt, carried as given.** There are no run-time-sized parallel sets and no new GraphScene construct for loops: a loop is an ordinary capped cycle of nodes over the index. PAUSE and the time stop are honoured only at a clean boundary, right after a commit. The time-based self-pause stays as the backstop. Each node is one agent dispatch, and the work and its tick land in one commit.

**Decided by this plan** (each is recorded in `docs/flow-graph-walker.md` by Task 17):

- **GraphScene learns the pending set and nothing else.** `RunSignals.pause_requested(pending)` is handed the members of the pass about to go out (Task 3). This is the research's by-party decision, `docs/run-phases-graph-research/README.md` → *"graphscene: `pause_requested(pending)`"*. Whether a set is a boundary, what a unit is and what time it needs are the host's. So `Halt("pause")` stays GraphScene's only pausing halt; the host remembers why it said yes (`FileRunSignals.halted_by`, Task 5), and the host's exit code turns a time stop into the `budget` stop kind (Tasks 6 and 15). A set flagged `atomicWithPredecessor` is still never asked, so it skips PAUSE and the time check, never STOP.
- **Where a boundary is.** A `BoundaryRule` decides which sets are boundaries and how many seconds each needs (Task 4).
  - The planning row and the setup row keep today's rule: every set is a boundary (`EverySet`).
  - A loop row's rule, `UnitBoundary` (Task 10), makes only the `pick` call a boundary. At `pick` it budgets the whole unit about to start, from the index's first open entry: its layer count times the implementer estimate (twice that with per-unit review), plus one call allowance for the commit. Inside a unit — between layer implementers, before the commit — PAUSE and the time check therefore wait for the unit's commit. Only a crash or a kill re-runs a unit.
- **Where the remaining time comes from.** It is `HARNESS_JOB_DEADLINE_EPOCH` in the driver's environment: `devscene-run.yml` sets it to the job's start plus the step timeout, on hosted and self-hosted runners alike. Unset, empty or not a run of decimal digits means no deadline, so the check never stops the run. **A local watcher run is never stopped by it:** the watcher's local launch unsets every name outside `SESSION_ENV_BASE`, and the variable is not in that list. Task 1 pins this.
- **What a node needs.** The estimates are flow-host `Final` constants, not `devscene.config.json` keys, on the precedent of `host/run_control.py` → `MAX_CONCURRENT_DISPATCHES`.
  - `DISPATCH_SECONDS` is 960: the measured 95th percentile, 15.5 minutes, rounded up to a whole minute (`cli/templates/github/workflows/devscene-run.yml` → *THE SELF-PAUSE POINT, MEASURED*).
  - `CALL_SECONDS` is 60. This is an allowance, stated as one and not measured.
  - A set of `d` dispatches needs `ceil(d / MAX_CONCURRENT_DISPATCHES)` dispatch estimates, plus one call allowance when it holds a call.
  - A wrong estimate is covered by the self-pause backstop.
- **A row's run always sends its first set.** The time check is not asked at the first boundary a `FileRunSignals` answers. Without this, a chained job could stop before anything ran and chain again, doing no work until `DEVSCENE_MAX_CHAIN` ran out (`harness-runs/lessons.md` → *"Every automatic retry in an unattended path is bounded …"*).
- **The budget stop writes the pause record a PAUSE writes** (`PAUSE_PROGRESS.md` block and `PAUSE_ACK`). That way the watcher's existing pause arm, which only a run that yielded at a clean boundary reaches, still classifies it. The first stdout line `stopped: budget` is what tells it apart. The watcher then records `pause_reason` `deadline`, keeping `user` when that is already recorded. Job mode answers `deadline` with decision `continue`, no `paused` notification and no auto-resume, exactly as it answers `budget`. The new value is deliberately distinct from `budget`, which is the job's own dropped PAUSE (Tasks 1 and 2).
- **The loop's shape** is `pick` → `implement` → [`review`] → `advance` → `commit` → `push` → `pick`, in GraphScene format 6. The canonical node block and its two variants live in `devscene-flow-host/tests/entry_loop_graph.py` (Task 12), which each phase's item copies into its own graph file.
  - The entry and its layers are always read from the committed index's first `[ ]` entry; nothing about the unit is kept in the walk. The layer is the `layer` counter, reset at `pick` and incremented by `advance`.
  - `implement` routes `implemented` to `review` (or to `advance` without review), `prohibited` to `advance`, `already_passing` to `advance` only on a row that admits it (else `<escalate>`), and `blocker` / `error` to `<escalate>`.
  - `review` routes `FAIL` back to `implement` with `increment: iteration` (cap 5, `onCap` `<escalate>`).
  - `commit` is flagged `atomicWithPredecessor`; every function node routes `error` to `<ask>` resuming at itself.
- **The progress guard** is `pick`'s: within one drive, once a `commit_entry` has run since `pick` last returned an entry, that entry still being the first `[ ]` is `Failed("agent", …)`. An entry that never ticks cannot loop forever. A dispositioned or already-passing unit ticks `[x]`, so the guard never fires on it (Task 10).
- **Resume.** A loop row's drive publishes and restores the run copy (`host/drive_start.py` → `prepare_drive`, whose `restore-run-copy.sh` already removes untracked, non-ignored files outside `<stateDir>/`). It never continues a live walk across drives, with two exceptions, checked first:
  - an unanswered park raised by one of the graph's nodes stays parked and runs nothing;
  - an answered function-node park re-runs that node alone, so a failed commit is retried without re-running the unit.

  Otherwise the walk starts at `pick`, so a unit a crash or kill interrupted re-runs whole (Task 13).

**Where the code lives, in ship order** — the configured `layers[]` order (`cli`, `graphscene`, `devscene-flow-host`), with the catch-all `general` task last:
- **cli.** Task 1 teaches the watcher the `stopped: budget` line and the `deadline` reason. Task 2 states the `deadline` pause in `remote-run.sh` and pins that `continue` chains it. Both land before the driver can print that line, which is harmless: a line no producer prints yet is simply never matched.
- **graphscene.** Task 3 changes `RunSignals.pause_requested` to take the pending set. **Between Task 3 and Task 5 the flow host's `FileRunSignals` and its test fake in `devscene-flow-host/tests/test_claude_executor.py` keep the no-argument method**, so the flow host's typecheck leg and its run-mode suites report the mismatch until Task 5 lands. Task 5 is the task that gives them the argument.
- **devscene-flow-host.**
  - The time check: `host/time_budget.py` (Task 4), `FileRunSignals` (Task 5), the planning row's budget stop (Task 6) and the driver's `stopped: budget` (Task 7).
  - The loop's records: the readiness index and `layers[]` (Task 8), and the `--unit` commit call (Task 9).
  - The loop's host pieces: functions and `UnitBoundary` (Task 10), prompts and executor (Task 11).
  - The canonical graph (Task 12), the drive's entry (Task 13), the row runner (Task 14) and its exits (Task 15), and the README (Task 16).
- **general.** Task 17 records the decisions in `docs/`, brings the developer documents in line, and re-copies the three changed outer-loop scripts (the watcher, `remote-run.sh` and `lib/harness-run-lib.sh`) into the self-adopted `scripts/`.

**Not this branch's work** (the task prompt's `## Not this branch's work`):
- Phase A's graph file, its `PHASE_TABLES` row, its `_ROW_RUNNERS` adapter over `run_entry_loop` and `act_on_loop_exit`, and every other phase's row.
- Delivering an answered escalation's text to the unit's implementer.
- The docs phase's target list.
- Parallel sets.

**Owed real-run checks**, which no task of this branch can run because no shipped graph walks a loop yet. Task 17 records them as not yet run:
- a GitHub job whose remaining time does not fit the next unit stops before it with the budget kind, and the chained job resumes at that unit;
- a local run is never stopped by the time check;
- a unit killed between two layer implementers re-runs whole on the next drive, with no leftover files.

**Top risks:**
- **A budget stop that chains jobs which never make progress.** Task 5's first-boundary exemption guards it, and Task 5's tests assert it on the second boundary only.
- **A watcher that misreads the driver's budget stop.** Without the stop line it would be read as an API-overload pause, auto-resumed inside a job that has no time left. Task 1 keys the `deadline` reason on the first stdout line, before the pause arm reads the registry. Its job-mode case asserts decision `continue` with no auto-resume.
- **A loop that stops mid-unit, or that never stops.** A PAUSE or time stop that fires between layer implementers would leave uncommitted work for the restore to wipe. An entry that never ticks would loop forever. Task 10's `UnitBoundary` answers only at `pick`, its guard fails a non-ticking entry, and Task 12's walk tests assert both against the canonical graph.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker:**
- the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop;
- the orchestrator itself in the supervised flow, which runs none.

No implementer changes a marker here, or edits any other line of this section, in an index a run is iterating. `[ ]` markers anywhere else (sub-step bullets inside the per-task files) are informational progress markers only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_entry_loops_budget_stop/task_<K>_plan.md`, in ship order: the configured layer order, with the catch-all layer last.

1. [x] **Task 1** — Classify the run driver's `stopped: budget` as a `deadline` pause that chains the next job _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — State the `deadline` pause in `remote-run.sh` and pin that `continue` chains it under `DEVSCENE_MAX_CHAIN` _(layer: cli)_ _(points: 10)_
3. [ ] **Task 3** — Hand `RunSignals.pause_requested` the set about to go out _(layer: graphscene)_ _(points: 20)_
4. [ ] **Task 4** — Add `host/time_budget.py`: the job deadline, the node estimates and the boundary rule _(layer: devscene-flow-host)_ _(points: 15)_
5. [ ] **Task 5** — Make `FileRunSignals` answer PAUSE and the time check per pending set _(layer: devscene-flow-host)_ _(points: 15)_
6. [ ] **Task 6** — Stop the planning row before a set that does not fit the job's remaining time _(layer: devscene-flow-host)_ _(points: 20)_
7. [ ] **Task 7** — Print `stopped: budget` from `devscene-run-driver` _(layer: devscene-flow-host)_ _(points: 10)_
8. [ ] **Task 8** — Read the readiness index and `layers[]` into records _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Add `commit_unit`, the `--unit` commit call _(layer: devscene-flow-host)_ _(points: 10)_
10. [ ] **Task 10** — Add the loop row's function host, its progress guard and `UnitBoundary` _(layer: devscene-flow-host)_ _(points: 20)_
11. [ ] **Task 11** — Build the loop's implementer and reviewer prompts and its executor wrapper _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Add the canonical loop graph and walk it under GraphScene's run mode _(layer: devscene-flow-host)_ _(points: 20)_
13. [ ] **Task 13** — Decide where a loop row's drive enters _(layer: devscene-flow-host)_ _(points: 15)_
14. [ ] **Task 14** — Add `run_entry_loop`, one drive of a loop row _(layer: devscene-flow-host)_ _(points: 20)_
15. [ ] **Task 15** — Act on a loop row's exit, the budget stop included _(layer: devscene-flow-host)_ _(points: 20)_
16. [ ] **Task 16** — Describe the time check and the per-entry loop in the flow host's README _(layer: devscene-flow-host)_ _(points: 10)_
17. [ ] **Task 17** — Record the decisions in the developer documents and re-copy the self-adopted scripts _(layer: general)_ _(points: 20)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt (`harness-runs/task_prompts/feat_entry_loops_budget_stop_task_prompt.md`): *"The budget stop kind. The watcher and `remote-run.sh` classify it apart from a PAUSE, and `remote-run.sh continue` chains a new job on it the way it does after a self-pause, still bounded by `DEVSCENE_MAX_CHAIN`."*, together with *"`pause_requested` takes no argument today … It needs the pending node(s), or the whole unit about to start."* The register covers every corpus statement of the driver's stop kinds, the pause reasons, the silent budget continuation, and GraphScene's `RunSignals` / `pause_requested`.

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root:

```
git grep -lE 'stopped: (park|pause|undelivered)|pause_reason|pause_requested|RunSignals|reason budget|`budget`|budget is silent|boundary time check' -- plugin docs devscene-flow-host/README.md graphscene/README.md README.md ARCHITECTURE.md cli/templates/scripts/README.md .claude/context ':(exclude)docs/run-state-record-research' ':(exclude)docs/run-phases-graph-research' ':(exclude)docs/team-features-research' ':(exclude)docs/scene-integration-layer-research' ':(exclude)docs/ai-demand-research'
```

The five excluded directories are dated research records. `.claude/context/conventions.md` → `## Documents of record` makes them records of what was found on their date, superseded rather than edited. Shell and Python sources are application source, covered by Tasks 1–16 and not by this register.

**No standing-artifact entry is owed.** No tracked check matrix under `harness-runs/` carries rows over these files. `harness-runs/` holds run-artifact directories, `README.md`, `lessons.md` and `improvement_suggestions.md`, and none of them is a check matrix.

**Closure invariant:** every file the command entry prints appears as a row below.

| # | Site | Copy | Evidence (what the derivation matched) | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `.claude/context/graphscene.md` → `## What this layer owns, and what it is not` (*"STOP and PAUSE … are the host's, reached only through `RunSignals`"*) | — | `RunSignals` | `no-change` | a conventions document is never a plannable target; the sentence still holds after Task 3, since PAUSE stays the host's answer through `RunSignals`, so no stale rule is recorded |
| 2 | `devscene-flow-host/README.md` → `## The layers` / the host-module listing naming `FileRunSignals` … `MAX_CONCURRENT_DISPATCHES`, and `## The command line` (the run driver's status `3` kinds) | — | `RunSignals` | `change` | Task 16 — `## The command line` gains `budget`; the module listing gains the time check and the loop |
| 3 | `docs/development.md` → Gate 12 rounds 2, 3 and the later rounds' `(reason budget)` lines, and `pause_reason: killed` | — | `reason budget`, `pause_reason` | `no-change` | dated measurements of the hosted self-pause, which this branch does not change |
| 4 | `docs/flow-graph-walker.md` → `## 5. The two drivers` (*"Status `3` prints `stopped: park\|pause\|undelivered\|stop\|kill-switch`"*) and `### Item 4` → **Superseded 2026-11-27** (*"clears every pass of a set against the host's `FileRunSignals`"*) | — | `stopped: park`, `RunSignals` | `change` | Task 17 — adds `budget` to the kinds and a dated section recording this branch's decisions; the 2026-11-27 paragraph is a dated record and stays |
| 5 | `docs/github-run-control.md` → **The budget is silent.** | — | `budget is silent` | `change` | Task 17 — a `deadline` continuation is silent too |
| 6 | `docs/remote-execution.md` → the lifecycle paragraph (*"A `budget` continuation sends neither notification nor lifecycle comment"*), its **Reason:** (*"A `budget` pause … sends no `paused`"*), the self-pause measurement and **The pause note belongs to the run that wrote it.** | — | `` `budget` ``, `pause_reason` | `change` | Task 17 — the first two passages gain the `deadline` stop; the measurement and the pause-note passage stay (a `deadline` stop writes its pause note and is acknowledged) |
| 7 | `docs/sandbox-verification.md` → the `pause_reason: killed` row | — | `pause_reason` | `no-change` | a killed job's record, unchanged |
| 8 | `docs/watcher.md` → the run-status table's `paused` row, the driver-stdout row (*"`stopped: undelivered` also prefixes the `paused` notification"*), and the `pause_reason` `unfinished` passages | — | `pause_reason`, `stopped: undelivered` | `change` | Task 17 — the `paused` row and the driver-stdout row gain `stopped: budget` → `deadline`; the `unfinished` passages stay |
| 9 | `graphscene/README.md` → `## What it is` (the `run_control.py` row and the execution paragraph naming `RunSignals`) and the protocol listing | — | `RunSignals` | `change` | Task 3 — states that `pause_requested` is handed the pending set; the protocol listing's names are unchanged |
| 10 | `plugin/commands/branch-answer.md` → the `pause_reason: expired` sentences | — | `pause_reason` | `no-change` | an expired bundle's handling, unchanged |
| 11 | `plugin/commands/branch-resume.md` → **`paused`**, any `pause_reason` | — | `pause_reason` | `no-change` | resumes every `paused` reason alike; a `deadline` record resumes as a `budget` one does |
| 12 | `plugin/commands/branch-status.md` → printing `pause_reason` and the `unfinished` guidance | — | `pause_reason` | `no-change` | prints any non-empty reason verbatim; only `unfinished` carries its own guidance |
| 13 | `plugin/instructions/autonomous_pause_and_ledger.md` → the relaunch clause (*"kept the `user`, `usage` or `budget` pause that session never acknowledged"*) and the `unfinished` classification | — | `` `budget` ``, `pause_reason` | `no-change` | a `deadline` stop is always acknowledged — the driver writes its `PAUSE_ACK` — so it is never a pending pause that clause names |
