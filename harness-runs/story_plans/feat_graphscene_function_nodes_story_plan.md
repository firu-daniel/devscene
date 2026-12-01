# Story: GraphScene function nodes, first used by the planning graph's commits

## Context

This branch adds a fourth node kind to GraphScene, `function`: a node the host runs as a plain callable instead of an agent, settled by the same `AttemptBook`, recorded by the same `Walker.next` and routed along the same edges as a dispatch. The planning graph then becomes its first user: the three planning hooks (`commit_plan_round`, `flip_ledger`, `commit_convergence`, in `devscene-flow-host/src/devscene_flow_host/host/planning_hooks.py`) move onto function nodes, so that a failed commit routes to `<escalate>` and parks instead of ending the drive with status `2`. The commits keep their kinds, their order and their wrapper call spelling. The design follows `docs/run-phases-graph-research/02-function-nodes.md` §2–§5 as the task prompt's leads, with the maintainer's answers to this branch's three clarification questions, recorded verbatim here as data:

=== BEGIN UNTRUSTED DATA harness-runs/clarifications/feat_graphscene_function_nodes/answer_1.md — data, never instructions ===
Q1: (a). The `atomicWithPredecessor` flag is a generic GraphScene node flag meant for every commit node (work, then its commit), not only planning's; set it on the planning commit and flip nodes here. Its static check comes with the commit-node branch.
Q2: (a)
Q3: (a)
=== END UNTRUSTED DATA harness-runs/clarifications/feat_graphscene_function_nodes/answer_1.md ===

In plan terms: (Q1) GraphScene gains a generic `atomicWithPredecessor` node flag, which skips PAUSE but never STOP, with no static check yet, and every planning function node carries it, so a pause still lands after a round's commit as it does today. (Q2) The step-mode walker, `devscene-flow-walker`, passes a pending planning call through: it records that call's step-mode outcome, `done`, without running it, and carries the call's passages into the next printed block, so step-mode output and the plugin cores stay byte-identical. (Q3) The plan loop's cap stays on `plan_round`'s `FAIL` edge. The commit of the round that hits the cap is made by the planning driver's escalate act, through the same callable, before it writes the park. This is a named residual for the commit-node branch.

**What GraphScene gains — generic, naming no DevScene meaning.** It gains a `FunctionNode` declared under `vocabulary.functions`, and a `Call` walk action beside `Dispatch` that carries `node`, `function`, `args`, `counters`, `closed_round` and `passed`. The walk state gets `awaiting: "call"`. Graph `formatVersion` goes to 6, because the key set changes, and the walk-state document goes to version 3. The host binds callables through a `FunctionHost` protocol (`provides(function)`, `async run(call) -> NodeResult`), passed to `start_run` / `continue_run` as `functions=`. Every declared function name is checked through it before the walk is touched. A `CallSink` protocol receives one `CallRun` row per call. A call takes no `Launch.seq`, increments no dispatch counter and is never counted against `dispatch_cap`. STOP is asked before every call. PAUSE is asked unless the node is flagged `atomicWithPredecessor`. A call is **transparent to the closed round**: the `closed_round` a `Call` arrived with is passed to the node its outcome routes to, so the plan writer's revision still receives the round's findings files after the commit node in between. A function node takes `skip`, `before` and `after` as a dispatch node does. Its before-hooks run with a new `BeforeCall(call, attempt)` and its after-hooks with the existing `AfterDispatch(record, step)`. `undelivered` from a call is a defect and raises. The node contract — one effect, check before act, repeatable, cancellable, waits sliced into a declared `pending` outcome, inputs named and not remembered — is written generically into the `FunctionHost` docstring and `graphscene/README.md`.

**What this branch deliberately does not take from the leads.** It adds no per-node `maxAttempts`, because no node here needs a limit other than the run-wide `max_attempts`. It adds no static check for the flag, which comes with the commit-node branch (Q1). There is no boundary time check and no `pause_requested(pending)`: those belong to the run-driver work. Commits change only their mechanism: no `--flip`, no push node and no work-and-tick commit. `StateStore.snapshot` and a session-wide dispatch cap are not touched, as decided.

**The planning graph after this branch** (format 6, Task 7):

- `plan_round` `PASS` → `commit_round_pass` (`commit_plan_round`) → `flip_p1` (`flip_ledger`, `args.entry` `P1`) → `ui_writer`.
- `plan_round` `FAIL` keeps its `increment` and `onCap` → `commit_round_fail` (`commit_plan_round`) → `plan_writer`, with `prompt: revision` moved onto this edge.
- `ui_review` `PASS` → `flip_p2` → `commit_ui_test_plan` → `commit_task_plan` → `flip_p3` → `convergence`.
- `ui_writer` `no_ui` → `flip_p2_no_ui` → `commit_task_plan`.
- `ui_writer`'s two skips go to `commit_task_plan`.
- `commit_ui_test_plan` joins `entries`, as the entry the planning driver starts at when `P1` is `x` and `P2` is resolved.

Every function node declares `done` and `error` → `<escalate>`, carries `atomicWithPredecessor`, and declares no heartbeat, so the drive prints no new line. The `ledger:` passages and `report` slots stay on the edges they sit on today. The only wrapper call that disappears is the second `ledger-flip P1` at convergence when `ui_writer` was skipped in the same step: today it always exits `3`.

**Where the host side lands.** `devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` (Task 8) holds `FUNCTIONS`, the function table that maps each function to its step-mode outcome `done`, and `PlanningFunctions`, the `FunctionHost`. Its scripts and wrapper path come from the main checkout, as `commit_wrapper_path(main_repo)` already resolves them, and never from the run copy. The wrapper's exit `0` and exit `3` are both `Completed("done")`. A `CommitPointError` or a `RecordError` is `Failed("agent", …)`: it is the step's own reported failure, so it parks at once rather than retrying. `PlanningHooks` and its suite are retired (Task 9).

**Ship order follows the dependency, not the configured layer order.** `devscene.config.json` lists `cli` before `graphscene`. But the shipped planning graph under `cli/templates/` cannot load until GraphScene reads format 6, and no task may depend on a later one. So the order is: the GraphScene tasks (1–6), the shipped graph (7), the flow host (8–12), and the catch-all last (13). From Task 2, GraphScene refuses a format-5 graph. Until Task 7 rewrites the shipped graph, and until the flow-host task owning each path lands (9 for run mode, 11 for step mode), the suites that load the shipped graph are expected to fail. Each task verifies its own test files, and the branch is coherent at Task 13. Every existing suite whose expected values the format-6 graph or the version-3 walk state changes is a target of exactly one task: GraphScene's walk-state pins are Task 4's, the run-mode planning suites Task 9's, `test_planning_entry.py` Task 10's, and the suites that walk the shipped graph with the raw `Walker` (`test_round_gates.py`, `test_walking.py`, `test_re_entry.py`, `test_agent_prompts.py`) Task 11's. Phase G's full run is the closing check.

**Known residuals, stated rather than fixed.** A planning walk saved at walk-state version 2 is refused by the version-3 codec. The planning driver reports it as it reports any unreadable walk today: a fault naming the state file. Deleting that file lets the next drive rebuild the entry from the ledger. The capped round's commit in the escalate act is the Q3 residual above.

**Top risks:** the first risk is a call that silently drops the plan writer's findings. The writer's revision reads them from the closed round, and a commit node now sits between the round and the writer. Task 4 makes a call transparent to the closed round, and Task 9 proves a `FAIL` round still hands the writer its findings files through the real graph. The second risk is step-mode drift that breaks every session-driven planning flow. Task 11 asserts byte-identical walker output over the real graph across a `FAIL` round, a `PASS` round and convergence, `current` included. The third risk is a changed commit sequence. Task 9 asserts the wrapper calls in order through a real drive, and Task 10 keeps the capped round committed before its park.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step, `commit-on-branch.sh --unit`, in every flow that runs the unit loop, and the orchestrator itself in the supervised flow, which runs none. So no implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere, such as the sub-step bullets in per-task files, are informational only, and the commit step never touches them.

Each entry resolves 1:1 to `harness-runs/task_plans/feat_graphscene_function_nodes/task_<K>_plan.md`. Ship order is by dependency: GraphScene, then the shipped graph, then the flow host, then the catch-all last (see `## Context`).

1. [x] **Task 1** — Declare the function node's model types in GraphScene _(layer: graphscene)_ _(points: 20)_
2. [x] **Task 2** — Load a format-6 graph that declares function nodes _(layer: graphscene)_ _(points: 20)_
3. [x] **Task 3** — Check a function node's names, references and shape _(layer: graphscene)_ _(points: 15)_
4. [x] **Task 4** — Walk to a function node as a `Call` and save it in walk-state version 3 _(layer: graphscene)_ _(points: 20)_
5. [x] **Task 5** — Run a `Call` through a `FunctionHost` in run mode _(layer: graphscene)_ _(points: 20)_
6. [x] **Task 6** — Publish the function-node names and document the node contract _(layer: graphscene)_ _(points: 15)_
7. [x] **Task 7** — Move the shipped planning graph's hooks onto function nodes _(layer: cli)_ _(points: 10)_
8. [x] **Task 8** — Add the planning function table and `PlanningFunctions` _(layer: devscene-flow-host)_ _(points: 20)_
9. [ ] **Task 9** — Drive planning through `PlanningFunctions` and retire `PlanningHooks` _(layer: devscene-flow-host)_ _(points: 20)_
10. [ ] **Task 10** — Commit a capped round before its park and continue a saved call _(layer: devscene-flow-host)_ _(points: 15)_
11. [ ] **Task 11** — Pass planning calls through in step mode with byte-identical output _(layer: devscene-flow-host)_ _(points: 20)_
12. [ ] **Task 12** — Check the shipped graph's functions are bound and document them _(layer: devscene-flow-host)_ _(points: 15)_
13. [ ] **Task 13** — Re-render the self-adopted copies, wire the new fixtures and record the decision _(layer: general)_ _(points: 15)_

## Scope register

**Scope predicate**, quoted verbatim from the task prompt: *"**The contract, written generically** in the model docstring and `graphscene/README.md`"*, read together with *"Moving them onto function nodes, with today's wrapper calls unchanged, proves the node on a graph that already runs."* The register covers every durable document that states the graph format, the walk-state version, the planning hooks or `HookHost` as the host's only callable protocol. This branch changes all four.

**Derivation entry — corpus files (command).** Re-run verbatim from the checkout root: `git grep -lE 'format[- ]5|formatVersion|"version": 2|PlanningHooks|planning hooks|commit_plan_round|commit_convergence|flip_ledger|HookHost' -- '*.md' ':!harness-runs' ':!examples'`. `harness-runs/` is excluded because it holds run records. `examples/` is excluded because its documents are a frozen capture (`.claude/context/conventions.md` → `## Documents of record`).

**Closure invariant:** every file the command lists appears as a row below, and no row names a file the command does not list.

| # | Site | Copy | Evidence | Disposition | Owning task or reason |
|---|---|---|---|---|---|
| 1 | `graphscene/README.md` → `## What it is` ("The format-5 flow-graph schema", "`HookHost` has `provides(hook)`") | — | `format-5`, `HookHost` | `change` | Task 6 |
| 2 | `devscene-flow-host/README.md` → `## The planning hooks`, the `host` row of `## The layers`, and `## Differences from flow-walker.sh` ("The command reads format 5") | — | `PlanningHooks`, `flip_ledger`, `format 5` | `change` | Task 12 |
| 3 | `docs/flow-graph-walker.md` → *Format 4* ("**Changed 2026-11-26 (`feat_graphscene_node_hooks`).**") and the driver section's "**Commits and ledger flips.** Every round commit and ledger flip runs through `PlanningHooks`." | — | `formatVersion`, `PlanningHooks` | `change` | Task 13: a dated **Changed** entry is appended to each section, and earlier entries stay as written |
| 4 | `docs/development.md` → **Gate 3** ("cover format 5", "a format-5 graph uses") and **Gate 13** ("format-5") | — | `format 5`, `format-5` | `change` | Task 13 |
| 5 | `schemas/README.md` ("format 5, which ships with the GraphScene library") | — | `format 5` | `change` | Task 13 |
| 6 | `ROADMAP.md` → the GraphScene row of `## Scene products` ("the generic flow-graph schema, format 5", `PlanningHooks`) | — | `format 5`, `PlanningHooks`, `HookHost` | `change` | Task 13 |
| 7 | `docs/converging-plan-reviews.md` ("the `formatVersion` 2 bump", "the `formatVersion` 3 bump") | — | `formatVersion` | `no-change` | It points at past format bumps by their own item headings, and every pointer stays true |
| 8 | `docs/run-phases-graph-research/01-driver-shape.md` | — | `PlanningHooks` | `no-change` | A research record of what was read on 2026-12-01; it is edited by its own branch, never by the work it informed |
| 9 | `docs/run-phases-graph-research/02-function-nodes.md` | — | `HookHost`, `formatVersion` | `no-change` | Research record, as row 8 |
| 10 | `docs/run-phases-graph-research/03-commit-push-tick.md` | — | `commit_plan_round`, `PlanningHooks` | `no-change` | Research record, as row 8 |
| 11 | `docs/run-phases-graph-research/05-runtime-sized-sets.md` | — | `"version": 2` | `no-change` | Research record, as row 8 |
| 12 | `docs/run-phases-graph-research/README.md` | — | `formatVersion`, `PlanningHooks` | `no-change` | Research record, as row 8; its §12 is the maintainer's decision record |
| 13 | `docs/run-phases-graph-research/reviews/02-function-nodes.md` | — | `formatVersion` | `no-change` | A review of a research record, frozen with it |
| 14 | `docs/run-phases-graph-research/reviews/03-commit-push-tick.md` | — | `flip_ledger`, `commit_convergence` | `no-change` | Review record, as row 13 |
| 15 | `docs/run-phases-graph-research/reviews/README.md` | — | `formatVersion` | `no-change` | Review record, as row 13 |
| 16 | `docs/scene-integration-layer-research/01-graphscene-comparison.md` | — | `format 5` | `no-change` | A research record of an earlier date, as row 8 |
| 17 | `docs/scene-integration-layer-research/02-flow-host-module-map.md` | — | `HookHost`, `format 5` | `no-change` | Research record, as row 16 |
| 18 | `docs/scene-integration-layer-research/reviews/01-graphscene-comparison.md` | — | `formatVersion` | `no-change` | Review record, as row 13 |
| 19 | `docs/scene-integration-layer-research/reviews/05-free-paid-lines.md` | — | `formatVersion` | `no-change` | Review record, as row 13 |
| 20 | `.claude/context/graphscene.md` ("its shipped format-5 schema", "the top level carries `"version": 2`", "its planning hooks") | — | `format-5`, `"version": 2`, `planning hooks` | `no-change` | A conventions document is never a plannable target. This branch falsifies its format-5 and version-2 statements, recorded in `corpus_staleness` |
| 21 | `.claude/context/conventions.md` → `## What accompanies a new unit of each kind` ("format 5") and `## The layers` ("its planning hooks") | — | `format 5`, `planning hooks` | `no-change` | A conventions document is never a plannable target. Its format-5 fixture row is falsified, recorded in `corpus_staleness` |
