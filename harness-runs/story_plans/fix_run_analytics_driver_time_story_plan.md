# Story: Run analytics count the driver's own time and agents

## Context

The run analytics derive the run's wall time from session events alone, so everything the run driver does with no session open (function nodes, gate rounds, the steps between sessions) is missing. The slowest sub-agent is picked only from dispatches made inside a session, so the agents the driver starts as sessions of their own are never considered. This story corrects both figures in the JSON record, the Markdown report and the `/devscene:branch-status` digest.

The fix rests on one observation. Every launch of a run, whether fresh, resumed after a park or resumed after a pause, is one subshell of the run watcher, which lives exactly as long as the run is working. A park, a pause by a person or by a usage limit, and a completed run all end that subshell. The watcher therefore records when each launch starts and stops, the analytics script copies those work intervals into the committed record, and the roll-up takes the union of the intervals and the session spans as the wall time. Stopped time needs no classification, because it lies between intervals.

Constraints on every task:

- Wall time is a union, never a sum, so agents running at the same time count once.
- The record stays `schema: 4`. The new key is optional, and a document without it keeps today's figures. Time an older run spent with no session open cannot be recovered.
- A failure to record or read an interval never changes a run's status, exit code or notifications, and never costs the session records.
- The shipped `jq` programs keep their jq 1.5 floor.
- The work is in `cli/templates/`. This repository's own rendered copies under `scripts/` and `harness-runs/*/README.md` are re-rendered by the maintainer in a separate commit after the merge, as after earlier branches, so this repository's own runs show the new figures only from then on.

**Top risks:** a launch that is killed writes no stop of its own, which would lose or stretch its interval; Task 2 writes the stop at both teardown sites and Task 3 bounds an interval left open by a crash. Every resume now changes the record, which an existing watcher suite asserts against; Task 3 updates that suite. The breakdown could stop adding up, or call a gate round idle; Task 4 gives time with no session open its own figure and tests the sum.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The orchestrator walks the `[ ]` entries below top-to-bottom. **Only the committing role flips a marker** to `[x]` — the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets in per-task files) are informational only; the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/fix_run_analytics_driver_time/task_<K>_plan.md`, in ship order.

1. [x] **Task 1** — Record each launch's start and stop in the watcher _(layer: cli)_ _(points: 20)_
2. [x] **Task 2** — Record the stop of a launch the watcher kills _(layer: cli)_ _(points: 8)_
3. [x] **Task 3** — Copy the work intervals into the analytics record _(layer: cli)_ _(points: 20)_
4. [x] **Task 4** — Compute wall time from the work intervals _(layer: cli)_ _(points: 20)_
5. [ ] **Task 5** — Pick the slowest sub-agent from driver-started agents too _(layer: cli)_ _(points: 10)_
6. [ ] **Task 6** — Describe the new figures in the branch-status digest _(layer: plugin)_ _(points: 8)_
7. [ ] **Task 7** — Describe the new figures in the watcher document _(layer: general)_ _(points: 10)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"The JSON record, the Markdown report and the `/devscene:branch-status` digest agree on both figures, and the text that explains them describes the new meaning."*

**Derivation entry 1 — documents that explain either figure (command).** `git grep -lE 'wall_ms|slowest_subagent|[Ss]lowest sub-agent|Wall, Active' -- '*.md' '*.txt' ':!harness-runs'`

**Derivation entry 2 — directory READMEs that name the run's log files or the record built from them (command).** `git grep -lE 'stream\.jsonl' -- '*autonomous_logs/README.md' '*run_analytics/README.md'`

**Derivation entry 3 — standing-ledger rules (procedure).** **Artifact:** `harness-runs/lessons.md`. **Traversal:** its `## ` headings in file order, then each one-line rule under them. **Decision rule:** a rule is reached when it states how a run's headline time or its slowest sub-agent is computed.

**Closure invariant:** every site each derivation entry reaches appears as a row below.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `cli/templates/state-dir/run_analytics/README.md` ("so the whole run's Wall, Active, Idle and Host-suspended figures count overlapping time once") | template | entries 1 and 2 | `change` | Task 4 |
| 2 | `docs/watcher.md` → `### Run analytics` ("wall is the length of the union of the sessions'") | — | entry 1 | `change` | Task 7 |
| 3 | `plugin/commands/branch-status.md` → step 4, **Run analytics** | — | entry 1 | `change` | Task 6 |
| 4 | `docs/scene-integration-layer-research/06-suite-as-built.md` → `### 2.4 Run analytics` | — | entry 1 | `no-change` | a dated research record; it lists "slowest sub-agent" among the recorded figures, defines neither figure, and stays true |
| 5 | `cli/templates/state-dir/autonomous_logs/README.md` ("A run's two files appear when it launches") | template | entry 2 | `change` | Task 1 |
| 6 | `harness-runs/autonomous_logs/README.md` | this repository's rendered copy of row 5 | entry 2 | `no-change` | `init` output; re-rendered with `scripts/` by the maintainer after the merge |
| 7 | `harness-runs/run_analytics/README.md` | this repository's rendered copy of row 1 | entry 2 | `no-change` | `init` output; re-rendered with `scripts/` by the maintainer after the merge |
| 8 | `harness-runs/lessons.md` → "the run's headline time is the union of their intervals, never their sum" | — | entry 3 | `no-change` | the rule still holds and binds Task 4; the ledger is append-only |
