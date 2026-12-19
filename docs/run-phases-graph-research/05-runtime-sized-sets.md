# Run phases on graphs research — Run-time-sized loops and parallel sets in GraphScene

**Who reads this:** the maintainer settling #504 → `## Decide first` → **Run-time-sized loops and parallel sets in GraphScene**, and the planning sessions of the unit-loop phases (A, A1.5, A2, C, C2, E, G, R3), the docs phase and the docs catalog loop. **It owns:** what GraphScene can express today for loops and sets, and a generic design for five things: per-entry loops; loops over waves; run-time-sized parallel sets whose members are short sequences; nodes that never run at the same time; and a join followed by a check whose failure goes to the member that owns it. It also owns how a partly finished set is resumed. **It does not own:** the waves feature itself (its story-plan shape, the separate-files rule, wave-end checks), the function-node declaration (fork 02), where the commit goes and how it fails (fork 03), and phase sequencing and handover (fork 01).

## How this was researched

Date: 2026-12-01. Route: read the GraphScene engine and model on branch `chore_run_phases_graph_research` (cut from `dev` at `11cb8c03`). Also read: the planning graph, the flow host's resume and entry code, the unit loop, QA and docs-phase instructions, the commit wrapper's staging rule, the watcher's reset, and issues #504 and #425 (with comments). After review, forks 01 and 03 were read for their resume rules. Four web sources, retrieved 2026-12-01, for prior art on this item only:

- LangGraph's graph API page: https://docs.langchain.com/oss/python/langgraph/graph-api
- LangGraph's subgraphs page: https://docs.langchain.com/oss/python/langgraph/use-subgraphs
- Airflow dynamic task mapping: https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html
- Argo synchronization: https://argo-workflows.readthedocs.io/en/latest/synchronization/

Statements are **Documented** (a source states it), **Inference** or **Unverified**. Nothing was run.

Searches that found nothing in `graphscene/src/`: no construct for iteration over a list, no node-level exclusivity or resource rule, and no instance key on a dispatch other than the node id.

## 1. What GraphScene expresses today

**The only parallelism is a round's fixed gates.** Node kinds are `dispatch`, `round` and `terminal` (`graphscene/src/graphscene/model/flow_graph.py:15`). A `RoundNode` carries `gates: tuple[str, ...]` (`flow_graph.py:133`), node ids written into the graph. The schema states `"parallel": { "const": true }` and that `gates` lists "the dispatch nodes this round dispatches together as one set and joins" (`graphscene/src/graphscene/schemas/flow-graph.schema.json:262-272`). `open_round` drops gates whose skip predicate holds and dispatches the rest as one `DispatchSet`. With none due, the round closes at once (`graphscene/src/graphscene/engine/transitions.py:347-367`, `:359-360`). The planning graph's `plan_round` is the one use (`scripts/flows/task_plan_writing.graph.json:126-151`). Documented.

**Everything is keyed by node id**, and that is what blocks running one node for several items:

| Place | Key | Citation |
|---|---|---|
| `Dispatch` | `node`, no item field | `graphscene/src/graphscene/model/walk_actions.py:67-77` |
| `OpenRound.records` | gate id | `graphscene/src/graphscene/model/walk_state.py:39-44` |
| `record_gate` refusal | "an outcome for '{gate}' is already recorded" | `graphscene/src/graphscene/engine/rounds.py:81-84` |
| Attempt counts | "Counts are kept per node id" | `graphscene/src/graphscene/engine/attempts.py:19` |
| Retry pass | `current = tuple(d for d in current if d.node in again)` | `graphscene/src/graphscene/engine/set_execution.py:126` |
| `Walker.next` in a set | `record_gate(graph, host, draft, node, …)` | `graphscene/src/graphscene/engine/walker.py:127-132` |

Documented.

**The join.** A gate's verdict outcome is recorded. A held outcome waits for the other gates and never cancels them. Once all are in, the first held gate's own edge is taken in `gates` order; otherwise `close_round` fails the round if any verdict is `fail` (`rounds.py:119-144`, `transitions.py:370-401`). Documented.

**Loops.** Any cycle of route edges is allowed. Check 3 (`fail-cycle-capped`) refuses only a cycle entered by a `fail`-verdict edge with no `increment` (`graphscene/src/graphscene/engine/static_check.py:158-181`). Every counter must declare a `cap` (`flow_graph.py:65-67`). An edge may `reset` and then `increment` a counter. `onCap` fires only when the edge declares one, so a cap with no `onCap` does nothing (`transitions.py:259-280`). Every `Dispatch` carries the counter values (`walk_actions.py:73`). Documented.

**Execution and safety.** `run_loop._drive` runs a `Dispatch` as a set of one and a `DispatchSet` as its dispatches, through `execute_set`. It records results through `Walker.next` only after the whole set returns (`graphscene/src/graphscene/engine/run_loop.py:255-293`). `clear_set` checks STOP, PAUSE and the dispatch cap before a pass: "No halt ever sends part of a set". A STOP or PAUSE raised while a pass runs "holds back none of its queued dispatches" (`graphscene/src/graphscene/engine/safety.py:3-10`; `set_execution.py:7-16`). The host's `before_dispatch` hook runs "before `Executor.run` and outside the `run_timeout_seconds` deadline", after the dispatch has taken its `seq` and attempt (`set_execution.py:21-25`). Each drive builds a fresh `AttemptBook` (`run_loop.py:122`, `:154`). Documented.

**Walk state.** The walk state is "a position, never a history" (`walk_state.py:9`). `OpenRound(round, number, due, records)` is the only set state (`walk_state.py:39-44`). The document is `"version": 2`: other versions are refused, never migrated (`graphscene/src/graphscene/adapters/walk_json.py:6-12`, `:62`). `Walker.start` sets every counter to 0 (`walker.py:6-8`). The flow host accepts that a lost walk loses its counters (`devscene-flow-host/src/devscene_flow_host/host/resume.py:16-17`). It also refuses to continue a saved step "when the ledger contradicts its first node" and rebuilds the entry instead (`devscene-flow-host/src/devscene_flow_host/host/planning_entry.py:16-21`, `_usable` at `:205`). Documented.

## 2. What the phases need

**Per-entry loop (every unit-loop row).** Step 1 takes "The **first `[ ]` entry**", and finding none ends the loop, "including on first entry, e.g. a resumed run" (`plugin/instructions/unit_loop_core.md:70`). A `**Task K**` entry has one layer (`:56`). A `**Finding K**` / `**Test K**` tag may list several layers, run bottom-up, with one commit after the last (`:58`, `:305-307`). The implementer returns `implemented`, `prohibited` (the dispositioned route), `already_passing` (that route on row `G.4`, escalate elsewhere) or `blocker` (escalate) (`:79-83`); the dispositioned route skips review and still flips `[ ]`→`[x]` (`:143`, `:151`). With per-unit review on, a `FAIL` increments `iteration` and escalates at 5 (`:128`). Exit 3 from the commit continues the loop (`:97`). Documented.

**Docs phase (Override H).** The docs phase does not walk a readiness index. A survey dispatch returns `targets`, and the loop walks that list (`plugin/instructions/docs_phase_instructions.md:36-39`). On `error` it logs, will "skip this target, and continue with the next" (`:39`). After a fix-loop cap of 3 it commits as-is (`:42`). Documented.

**QA (Phase E).** There is one `qa-tester` per still-`[ ]` test, in order, with the safety contract "before that dispatch" (`plugin/instructions/plan_orchestration_instructions_core.md:448-452`). A PASS is followed by a mark-pass commit (`:469`). All dispatches share one browser (`:476`). The re-test cap is `MAX_QA_ROUNDS = 3` (`:516`). Documented. This is a run-time-sized set whose member is a short sequence (tester, then a commit on PASS). It runs serially because of a shared resource, not because order matters. Inference.

**Waves (future, `ROADMAP.md:68`).** #504 asks for a loop over waves, a parallel set of members that are each "an implementer node, then its commit node", commits that never overlap, and a wave-end join and check routed to the owning member. Documented (issue #504).

**Constraint from the wrapper.** A unit commit stages every path in `git diff --name-status … <old_tip>` plus `git ls-files -z --others --exclude-standard` (`scripts/lib/unit-commit-lib.sh:28-32`). The ref moves only by compare-and-swap, which refuses with "moved under this wrapper" (`scripts/commit-on-branch.sh:1151`). Documented. Serializing commits therefore stops them colliding. In a shared working copy, though, one member's commit would still sweep up another member's half-written files. Parallel members need owned-path staging first, which belongs to the waves feature and fork 03. Inference.

## 3. Design options

### 3.1 Sequential per-entry loop

| Option | For | Against |
|---|---|---|
| **A. Cursor in the artifact**: ordinary nodes in a cycle; the host reads the current entry from the index (first `[ ]`) and the layer from a counter | No GraphScene change; matches step 1; a lost walk resumes from the committed index | The walk does not name the entry; a loop that makes no progress needs a guard |
| B. `foreach` node holding the list, or C. a graph generated per run | Entry named in the walk; or every node static | B copies the index into a second record a lost walk must re-read; C defeats core agreement and static checking (`docs/flow-graph-walker.md:211`) |

**Option A, worked through** (`fn` marks a function node, fork 02's):

- **`pick` (fn).** `next` when a `[ ]` entry remains, else `done`. `next` → `implement` with `reset: layer`.
- **`implement` (dispatch `layer-implementer`).** The entry comes from the index, the layer from `tag[counters.layer]`. Its outcomes route as follows:
  - `implemented` → `review`, or → `checks` when per-unit review is off.
  - `prohibited` → `advance`, with no review.
  - `already_passing` → `advance` on row G.4. Each row gets its own graph or a skip predicate, and on other rows `already_passing` is bound to `<escalate>`.
  - `blocker` → `<escalate>`.
- **`review` (dispatch `layer-reviewer`).** `PASS` → `advance`. `FAIL` → `implement` with `increment: iteration` (cap 5, `onCap` `<escalate>`).
- **`checks` / `advance` (fn).** `advance` routes `more_layers` → `implement` (`increment: layer`, `reset: iteration`) and `last_layer` → `commit`. Running the unit's own test files and the tree guards (`unit_loop_core.md:159-172`) stays inside the implementer's session, as today. A function node is needed only if a phase moves those checks out (the waves lead).
- **`commit` (fn).** `committed` or `nothing` → `pick`. Failures follow fork 03.

Each piece exists today; the composition is Inference. The `layer` counter must declare a cap (`flow_graph.py:65-67`), which is inert with no `onCap` (`transitions.py:261-264`). Documented.

**Progress guard.** If `commit` returns with the entry still `[ ]`, `pick` takes it again forever. The only backstop is `MAX_TOTAL_DISPATCHES = 800` (`plan_orchestration_instructions_core.md:109`). Proposal: `pick` records the last entry it returned in a host record, and fails `agent` if a `commit` has run since and the same entry is still `[ ]`. A dispositioned or already-passing unit ticks `[x]` (`unit_loop_core.md:143`), so the guard does not fire on it. Inference.

**The docs phase.** Its cursor is the survey's target list, and a skipped target is never ticked, so the guard would fire on it. Proposal: a function node writes the targets as a readiness-style list; a written target closes `[x]` with its commit, and a target skipped on `error` gets a distinct closed marker with the cause, through fork 03's proposed `--unit doc` front end. Inference. The docs **catalog** loop already walks `[ ]` entries.

The fix loops (A1.5, A2, C, C2, E.3, G.4, UR-A) and the catalog loop have the same shape. Inference.

### 3.2 Loop over waves

The wave loop is option A one level up. A `next_wave` function node returns `wave` while some wave holds a `[ ]` entry; the host takes the first such wave. The wave body is section 3.3's set. No GraphScene feature is needed. Inference.

### 3.3 Run-time-sized parallel set whose members are short sequences

This needs GraphScene work (section 1 table).

| Option | For | Against |
|---|---|---|
| **D. Round with `each: { items, graph }`** instead of `gates` | Reuses the join, held outcomes, verdicts, round number, `AfterRound` hooks and cap edges | Checks 8 and 9 gain a second branch |
| E. A new `map` kind; F. fixed slot gates; G. one node dispatching many | E separate code; F, G work today | E restates the join; F has a fixed bound; G contradicts the decided "one agent dispatch per node" |

**Proposal: D**, with each member a subgraph instance (section 3.3a). Prior art has the same shape. LangGraph's `Send` runs one node many times for map-reduce "when the number of items is only known at runtime", and reducers merge the workers' writes (graph-api page). Airflow expands a `@task_group` per input. Its page says the first `replace_defaults` "would be able to run before `convert_to_yaml("data2.json")` is done", so each item's chain moves on without waiting for the other items (dynamic-task-mapping page). Documented (web).

**Declaration (generic).**

```json
"vocabulary": { "items": { "open_members": {} }, "resources": { "tree": {} } },
"nodes": {
  "wave": { "kind": "round", "parallel": true,
    "each": { "items": "open_members", "graph": "member" },
    "outcomes": { "PASS": { "to": "wave_check" }, "FAIL": { "to": "wave_check" },
                  "blocker": { "binding": "<escalate>", "reason": "blocker" } } }
},
"subgraphs": {
  "member": { "start": "implement", "counters": { "iteration": { "cap": 5 } },
    "nodes": {
      "implement": { "kind": "dispatch", "agent": "layer-implementer", "outcomes": {
        "implemented": { "to": "commit" }, "blocker": { "to": "held_out" } } },
      "commit": { "kind": "function", "exclusive": "tree", "outcomes": {
        "committed": { "to": "done" }, "push_refused": { "binding": "<escalate>", "reason": "error" } } },
      "done": { "kind": "terminal", "returns": "PASS" },
      "held_out": { "kind": "terminal", "returns": "blocker" } } }
}
```

Rules, all Inference:

1. **Items come from the host**: `ItemHost.items(source, node) -> tuple[str, ...] | None`, beside `PredicateHost` (`walk_state.py:85-93`), `None` refused. Items are opaque strings.
2. **The list is fixed when the round opens**, since the host's answer shrinks as members commit. Zero items close the round as `pass` (`transitions.py:359-360`).
3. **A member is an instance of a subgraph** under `subgraphs`. The subgraph shares the parent's vocabulary and keeps its own `start`, `counters` and `nodes`. A terminal `returns` an outcome, and that outcome is the member's record. It must declare a verdict or `held` (`rounds.py:90-94`).
4. **The join is today's, per item**, with one point the gate join leaves open. A held member has no node of its own in the parent graph whose edge could be taken. So:
   - A held member's record takes **the round's own declared edge for that outcome**. In the example, `blocker` → `<escalate>` is declared on `wave`.
   - The round must declare an edge for every held outcome its subgraph's terminals can return. Check 9's round rules gain that clause.
   - A binding taken inside a member (a `stop` or an `interrupt`) ends that member as held, and it is re-taken unchanged at the join, after the siblings finish. This is how `rounds.py:131-142` re-takes a held gate's binding edge. An `interrupt` resumes at the member's node.
5. **Instance key.** `item: str | None` is added to `Dispatch`, `GateRecord`, `Launch` and the hook calls (`graphscene/src/graphscene/model/hooks.py:33-70`), and to `Walker.next(…, item=None)`. Attempts and retries are keyed `(node, item)`.
6. **One level of nesting at first.** A subgraph may not hold an `each` round.

**Clearing per launch, in the first version.** Inside an `each` round, `execute_set` clears **each launch** (STOP, PAUSE, the cap, and the host's node-boundary time check, decided in #504), not the whole pass, whether members are lock-step or pipelined. Otherwise a set serialized by `exclusive` runs back to back with no stopping point. Fixed rounds keep `docs/flow-graph-walker.md` → `### Item 4`'s whole-set rule. Fork 03's `holdSignals` on a member's commit node keeps a pause from falling between its work and its commit. Inference.

**Phase E under a remote time limit, walked.** QA is an `each` round over the still-`[ ]` tests: `qa_test` (`exclusive: browser`), then on `PASS` a `mark_pass` commit node (`exclusive: tree`, `holdSignals`). Say the job nears its limit during test 4 of 9. Before test 5 launches, the boundary check halts with `pause` and nothing in flight. Passed tests are already `[x]` in their own commits. The clean stop commits the per-dispatch QA files, as planning's `plan-round-partial` does (fork 01), and fork 01's pin after that commit keeps tests 1–4's records, so the next job launches test 5. If the job is killed instead, the 240-minute self-pause is the backstop, and the rebuilt walk re-runs only the tests still `[ ]`, re-testing any FAIL since the last commit. Inference.

**Why QA is an `each` round and not option A's loop**, given that `exclusive: browser` makes it serial: the round's join gives E.2's round verdict (PASS unless some test FAILs) and the merged-index step in one place. And when browsers can be isolated, dropping `exclusive` parallelizes it with no graph change. Inference.

**Pipelining** (a member's next node launching as soon as its record lands, rather than after the pass, `run_loop.py:263-293`) is a later `execute_set` change with the same walk state. Inference.

### 3.3a A member as a subgraph, or as an inline list of nodes

The maintainer asked for this comparison. LangGraph allows the first shape: "When the parent graph and subgraph share state keys, you can pass a compiled subgraph directly to add_node" (subgraphs page). Documented (web). The rest is Inference.

| Concern | Inline `body: [node ids]` | Subgraph instance |
|---|---|---|
| What a member can be | A straight chain. A loop inside a member needs counters per member, which the parent's one `counters` map cannot hold | Any graph, with counters per instance |
| Walk state | Per member, one node id plus its record | Per member, a nested `WalkState`; `pending` is the union of the members' dispatches. Version 3 either way |
| Resume, saved walk | Re-launch one node per member | Continue each nested state, counters and prompt variant included |
| Resume, rebuilt walk | Members still `[ ]` restart at `body[0]` | Members still `[ ]` start the subgraph fresh. Same cost |
| Static checks | New body-only checks; the parent's checks 1–3 must skip body edges | Checks 1–3, 8 and 9 (`static_check.py:1-18`) run unchanged on each subgraph, plus one interface check (rule 4) |
| Exclusive rule | Unaffected | Unaffected: the scheduler sees flat `(node, item)` dispatches; resources are declared once in the shared vocabulary |

**Proposal: subgraph instances**, on two grounds that hold today: existing checks cover each subgraph with no special case, and the same declaration later serves one-instance reuse (QA, which #504 → R4 says the user-review engine "reuses … if it is built as a subgraph", and fork 01's subgraph shape) or fixed rounds over different subgraphs, neither proposed here. A future ground, Inference: waves under per-unit review (#504 → R3) would loop inside a member; today UR-A runs sequentially under option A. The price is the nested walk state, which is also what makes a saved member resume exactly.

### 3.4 Nodes that never run at the same time

| Option | For | Against |
|---|---|---|
| **H. GraphScene rule**: `"exclusive": "<resource>"` on a node; the scheduler never has two in flight with one resource | Visible and statically checked; the dispatch waits before it takes its `seq` or attempt; testable with the stub executor; one rule for the QA browser and the commits | Holds in one process only |
| I. Host lock, inside `Executor.run` (a) or in `before_dispatch` (b) | Holds across processes; (b) waits outside the timeout (`set_execution.py:21-25`) | (a) the wait counts toward `run_timeout_seconds` (`set_execution.py:17-20`); (b) takes `seq` and attempt before waiting, holds one of the 5 slots while queued, and has no release point in GraphScene; both invisible in the graph |
| J. The wrapper's compare-and-swap | Already there (`commit-on-branch.sh:1151`) | Turns a race into exit 1, not a wait |

Argo has a template-level `synchronization` mutex, and needs a database only for locks across controllers (synchronization page). Documented (web). **Proposal: H, with J as the backstop.** In `_run_pass`'s launch loop (`set_execution.py:153-168`), skip any queued dispatch whose resource an outstanding dispatch holds. With one driver per working copy (fork 01), an in-process rule is enough. `exclusive` schedules only; it does not fix the staging problem in section 2. Inference.

### 3.5 Join, then a check whose failure goes to the owning member

**Proposal: the check writes a fix index and a fix loop walks it**, as rows `C`, `E.3` and `G.4` do today (`unit_loop_core.md:237-241`). The alternative, re-opening the `each` round for failing items, would put item lists on GraphScene edges and make "owner of a path", a DevScene meaning, an engine concern. The check is a function node. It maps each failing path to its owner (from the separate-files rule and each task's file list) and writes `**Finding K**` entries for the fix loop. The check → fix → re-check cycle takes a `fail` edge, so check 3 requires a capped counter. Where a path with no owner goes is the waves session's call. Inference.

## 4. Resuming a partly finished set

This extends the flow host's usable-step rule. Today a saved step is continued only when nothing contradicts it, and otherwise the entry is rebuilt; "the flow-progress ledger … wins over a saved walk" (`planning_entry.py:16-21`; `docs/flow-graph-walker.md` → `### The walk stays in the file store`). Documented.

**What the reset really does.** The stall watchdog, not the flow host, resets the copy: `read-tree --reset -u … "$HR_RUN_COPY_TIP"`. It moves no ref and runs no `git clean` (`scripts/lib/harness-run-lib.sh:4589-4609`, called from `scripts/autonomous-watcher.sh:5184-5205`). Tracked edits are reverted; files an implementer created stay untracked, and the unit commit's `--others` listing stages them (`unit-commit-lib.sh:28-32`). Documented. A member continued at `commit` after such a reset would commit its new files without its reverted edits and tick `[x]`: closed on partial work. A restarted implementer would also find stale files. Inference.

**Three parts to the rule** (Inference):

1. **Untracked files go with the restore.** This fork agrees with fork 03 §5's proposal: the driver's restore also removes untracked, non-ignored paths outside `<stateDir>/`. Fork 01 §3.4 step 1 has the driver restore a dirty tree to `HEAD` on every drive. Untracked leftovers count as dirty, so a drive after a watchdog reset runs that full restore itself. The flow host never needs to be told that a reset happened.
2. **Uncommitted members always restart on a new drive.** When a drive continues a saved or pinned walk with an open `each` round, every member whose entry is still `[ ]` is rewound to the start of its subgraph. Members whose entry is `[x]` keep their records. A member that recorded a verdict without committing keeps its record only if the walk is the pin taken after a commit that holds that member's evidence. Otherwise it restarts. This is a new `_usable` clause read off the committed index. It costs nothing at clean stops, which with `holdSignals` and per-launch clearing never fall between a member's work and its commit.
3. **Rebuilt walks re-enter at the round.** `Walker.start` gains an entry at an `each` round, by analogy with `RoundResume` (`walk_state.py:47-51`), but with no records: the item source offers only members still `[ ]`.

**Forks 01 and 03.** This agrees with fork 01's pin (continue it only when its commit equals `HEAD`): the pin picks the walk, and rule 2 picks which members in it to trust. It disagrees in part with fork 03 §5 case 2, which commits without restoring when `current` is a commit node. In an `each` round, `current` holds members at different nodes, and one shared tree cannot be restored for some and kept for others, so rule 2 takes precedence there. Case 2 stays right for a lone commit node. Inference.

Restore-and-re-run is a **lead** under #504's Commit item; only "work and tick in one commit" is decided there. Documented (issue #504).

Readiness ticks should not reuse the edge `ledger` field (`"ledger": "P1"`, `task_plan_writing.graph.json:138`; `LedgerPassage`, `walk_actions.py:58-64`): they are not ledger ids, and the wrapper writes them in the unit's commit. Inference.

**Saved state shape.** For `each` rounds, `OpenRound` gains `items` (the fixed list), `members: item → WalkState` and `records: item → GateRecord`. The document becomes `"version": 3`, and version 2 is refused (`walk_json.py:10-12`). Attempt counts never survive a drive, since `AttemptBook` is rebuilt per drive (`run_loop.py:154`), and members inherit that. Documented for the existing rules; Inference for the shape.

## Proposed decision

- **Sequential per-entry loops need no new GraphScene construct** (section 3.1): `pick` → `implement` → [`review`, capped at 5] → `advance` → `commit` → `pick`, with the entry read from the index (`unit_loop_core.md:70`), the layer from a counter, the implementer's outcomes routed as `:79-83`, and a progress guard in `pick`. The docs phase first writes its targets as a list with closed markers. Waves use the same pattern.
- **GraphScene gains `each: { items, graph }` on round nodes** (sections 3.3, 3.3a): subgraph members, a host `ItemHost`, a list fixed at open, held members routed by the round's own edge, and `item` on dispatches, records, launches, hooks and attempts.
- **Inside `each` rounds, STOP, PAUSE, the cap and the boundary time check apply per launch**, from the first version. Fixed rounds keep the whole-set rule.
- **Exclusivity is a GraphScene scheduling rule**, `exclusive: <resource>`, with the wrapper's compare-and-swap as backstop. QA uses `browser` now; waves would use `tree` later.
- **The wave-end check writes a fix index** that maps failing paths to their owners, and the fix loop walks it.
- **Resume** (section 4): a full restore including untracked files; on every new drive, every `[ ]` member of an open `each` round restarts, within fork 01's pinned walk; walk JSON version 3.
- **Changes by party.**
  - **graphscene:** `each`, `subgraphs`, `ItemHost`, `item` keys, per-launch clearing in `each` rounds, `exclusive`, walk JSON v3, check 9's held-outcome clause and the interface check.
  - **devscene-flow-host:** item sources; `pick`, `advance`, `next_wave` and the check callables; the progress guard; the `_usable` member clause; the untracked-file removal in the driver's restore.
  - **devscene:** unit-loop, QA and docs-phase instructions become graph text plus agent prompts; a closed-but-skipped marker for docs targets; owned-path staging waits for the waves feature.

## Dependencies on other items

- **Function nodes (02):** route on declared outcomes, receive counters and `item`, can carry `exclusive`.
- **Commit, push and ledger tick (03):** work and tick in one commit (decided); commits as function nodes; `holdSignals`; a restore that removes untracked files outside `<stateDir>/`; for `each` rounds, its §5 case 2 yields to section 4 rule 2.
- **Driver shape (01):** one driver per working copy; the pin's `HEAD` test picks the walk; every clean stop commits, with partial QA evidence, before it pins.
- **Orchestrator judgement (04).** Run-mode skips reach these graphs as predicates, as today.

## Open questions

- Is lock-step enough until waves land? Only a measured run shows how long fast members wait.
- Can QA browsers be isolated per test? If so, `exclusive` becomes a counted semaphore, as Argo's is. Unverified whether the browser MCP servers support it.
- Is removing untracked files in a run copy acceptable, given "No `rm` in the headless run" binds sessions and not the driver (fork 03, open questions)?
- On a mid-wave kill, should finished, uncommitted members be committed before the restore? That needs owned-path staging; it is the waves feature's call.
- Where does a wave-end failure on a path no member owns go?

## Fork verdict

GraphScene runs only fixed sets of distinct nodes, and it keys every record, attempt and retry by node id. Sequential per-entry loops need no new construct: counters, plain cycles and a cursor read from the committed index already express them, and I am fairly sure of that. The real feature is a round over host-supplied items, with each member a subgraph instance. With it go two scheduling changes: per-launch clearing inside such rounds, without which a serialized QA set has no stopping point, and an `exclusive` resource rule. After review, resume rests on a full restore (untracked files included) and on restarting every uncommitted member on each new drive; that fits fork 01's pin and departs from fork 03 only inside sets. I am least sure of the cost of the nested walk state and of the per-launch clearing; neither has been built or run.

## Review response

- MF1: applied. Section 4 restates the trap from `read-tree --reset -u` (no clean, untracked files swept in), drops "nothing left on disk", and adopts fork 03's untracked-file removal.
- MF2: applied. The mechanism is the driver's own dirty-tree restore (fork 01 §3.4 step 1) plus a new `_usable` clause read off the index; no reset signal is needed.
- MF3: applied. Per-launch clearing is in the first `each` version regardless of pipelining; the Phase E time-limit case is walked.
- SF1: applied. Section 4 extends `_usable` and "the ledger wins"; the edge `ledger` field is weighed and not reused.
- SF2: applied. Restore-and-re-run is labelled a #504 lead.
- SF3: applied. The `before_dispatch` variant is weighed in 3.4; H still wins.
- SF4: applied. Loops in members are labelled Inference about future waves; present grounds are check reuse and R4 / fork 01 reuse.
- SF5: applied. The docs phase gets a target list with a closed-but-skipped marker.
- SF6: applied. `prohibited`, `already_passing` and `blocker` are routed; the guard does not fire on dispositioned units.
- SF7: applied. A held member takes the round's declared edge; inner bindings are re-taken at the join; check 9 gains the clause.
- SF8: applied. Quotes are verbatim; the subgraph claim cites LangGraph's subgraphs page.
- SF9: applied. §5 merged into Proposed decision; "Room for later uses", decision bullets and verdict cut.
- NtH1: applied (inert `layer` cap). NtH2: applied (`AttemptBook` per drive). NtH3: applied (why QA is an `each` round).
