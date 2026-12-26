# Run phases on graphs research — synthesis

**Who reads this:** the maintainer settling #504 → `## Decide first`, and the planning sessions of the per-phase issues that copy its answers. **It owns:** the merged answer of six forks to the five **Decide first** items; one paste-ready text per item; the resolution of every conflict between the revised forks; where #504's text was found wrong or incomplete; the cross-fork risks; one list of open questions. **It does not own:** the evidence. Every finding is cited to the fork section that holds it (`03 → §2`), and its sources are cited there. Nothing was re-researched, except four code checks named below.

## How this was researched

**Date and route.** One round on **2026-12-01**, on branch `chore_run_phases_graph_research`, cut from `dev` at `11cb8c03`, under a brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)). Six forks ran in parallel. Forks 01–05 started from this repository, one **Decide first** item each. Fork 06 started from other engines' documentation and did not read 01–05. Mid-round, the maintainer framed subgraphs, parallel ones included, as a generic GraphScene question (`_brief.md` → *Framing*). Every fork review was **FAIL**. Every fork was revised by its author, who checked the findings against source. **No fork had a second review.**

| Fork | Review (MF / SF / NtH) | Review checks | Final state (from its Review response) |
|---|---|---|---|
| [`01-driver-shape.md`](01-driver-shape.md) | [FAIL](reviews/01-driver-shape.md) (2 / 9 / 5) | 31 citations, 0 fetches, 9 searches, 7 hard cases | All applied; SF9 in part |
| [`02-function-nodes.md`](02-function-nodes.md) | [FAIL](reviews/02-function-nodes.md) (2 / 7 / 4) | 31 citations, 3 fetches, 6 searches, 6 hard cases | All applied. Verdict moved (sandbox gap) |
| [`03-commit-push-tick.md`](03-commit-push-tick.md) | [FAIL](reviews/03-commit-push-tick.md) (3 / 9 / 3) | 34 citations, 0 fetches, 9 searches, 6 hard cases | All applied. Refused push reversed; commit count corrected |
| [`04-orchestrator-judgement.md`](04-orchestrator-judgement.md) | [FAIL](reviews/04-orchestrator-judgement.md) (3 / 8 / 6) | 41 citations, 0 fetches, 31 searches, 6 hard cases | All applied; SF3 in part. `context_notes:` given three carriers |
| [`05-runtime-sized-sets.md`](05-runtime-sized-sets.md) | [FAIL](reviews/05-runtime-sized-sets.md) (3 / 9 / 3) | 34 citations, 3 fetches, 9 searches, 6 hard cases | All applied. Resume on a full restore |
| [`06-prior-art.md`](06-prior-art.md) | [FAIL](reviews/06-prior-art.md) (2 / 7 / 6) | 18 citations, 31 fetches, 2 searches, 6 hard cases | All applied; MF1 in part. Exclusivity became a list |
| This synthesis | [FAIL](reviews/README.md) (2 / 5 / 5) | 46 fork citations, 7 code reads, 5 resume cases | See `## Review response` |

**Limits of the method.**
- **Read, never run.** Every design is unbuilt.
- **The revisions ran in parallel**, so forks that read each other saw a revised-in-progress state. Some cross-references are therefore stale; §7 names and resolves each.
- **No second review**, so the revisions are unchecked.

**Code checks for this synthesis.** The watcher commits run analytics after every session (`scripts/autonomous-watcher.sh:4170-4174`, called at `:3796`); the planning driver flushes observations once, at the end of a drive (`devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py:259`); the intake file is committed as the `observations` artifact (`host/observations.py:1-3`); `holdSignals` is the pre-review name (`reviews/03-commit-push-tick.md:32`); no artifact kind serves QA (`scripts/lib/unit-commit-lib.sh:496-576`); `stateDir` is `harness-runs` (`devscene.config.json:10`).

**Three kinds of statement**, as in `docs/paid-team-layer-research.md`: **Documented** (a fork cites a source), **Inference** (this synthesis's own unless attributed; every §7 resolution), **Unverified** (as a fork marked it).

---

## 1. The answer in brief

| Item | Settled answer |
|---|---|
| **Driver shape** | `devscene-run-driver --engine task\|user_review\|docs` walks a fixed phase table, re-reading the committed ledger before every phase. A resume publishes, restores the tree, continues from a pin whose evidence is unchanged, or else rebuilds from the ledger. A stop inside a unit re-runs the unit. The planning driver becomes the first row. |
| **Function nodes** | A `function` node kind bound by name through a `FunctionHost`. Calls share attempts, retries and edges, not the dispatch budget. The decision **does not hold** for the dev server, or macOS gates, until a sandbox route is chosen. |
| **Commit, push and tick** | Commit and push are two function nodes. `--flip <id>` puts the phase tick in the commit that makes its last artifact durable. The guard stays; the push node pre-detects a workflow change and parks for a hand push. |
| **Orchestrator judgement** | Seven duties carry judgement, not two; each gets a rule or an agent contract. Run mode: superseded 2026-12-04 — removed by `chore_remove_run_mode`, see **Run mode.** under `## 5. What replaces the orchestrator's judgement`. Seventeen agents get an optional `observations` field. |
| **Loops and sets** | Sequential loops are a cursor over the committed index. Parallel sets are `each` rounds of same-document subgraph instances, with per-launch signals and `exclusive: [<resource>, …]`. |

---

## 2. Driver shape

Sequenced phase graphs hold because the ledger is an ordered, monotonic list (`01 → §1.4`, `§2`; `06 → ## What transfers`). A lost walk loses only counters, refusal counts and some prompt variants (`01 → §1.2`).

**Text for #504**

```markdown
**Settled (research branch `chore_run_phases_graph_research`):**
- **Shape.** `devscene-run-driver --engine task|user_review|docs`, one phase table per engine in `devscene-flow-host` beside `CORE_FOR_FLOW`. Each ledger id sits in one row, checked against both template blocks; a row may chain graphs (`R4` = `ui_augment`, then `qa`); Phase D is one row; setup rows run every launch; the legacy G-before-D rule stays. The driver re-reads the committed ledger before every phase; nothing passes between phases in memory.
- **Resume, one rule.** (1) Each phase graph opens with the `publish` push node. (2) Tracked paths are restored to `HEAD` and untracked non-ignored paths outside `<stateDir>/` removed; untracked paths under `<stateDir>/` are kept, and outside planning, entry rules read only committed artifacts. A live walk is never continued across drives. (3) Continue from the phase's pin when its commit is an ancestor of `HEAD`, the ledger and the phase's evidence paths are unchanged since, and `_usable` accepts it; in an open `each` round, every member still `[ ]` whose work is not committed restarts its subgraph. (4) Else rebuild through the phase's entry rule, generalising `decide_planning_entry` and reading the phase's partial-commit artifacts. A pin is written after every commit node and after a clean stop's partial commit (planning's `plan-round-partial`). A clean stop inside a unit commits nothing of the unit and keeps the last pin, so the next drive re-runs the whole unit. Every driver commit touches an evidence path.
- **Store.** `<stateDir>/.flow_walker_state/<flow>/<enc>.json`, with host records and `pin/` per flow.
- **Planning.** `devscene-planning-driver` becomes the `task_plan_writing` row. The driver exits `0` with `next: <entry>` at the first row with no graph, then `next: done` once all exist.
- **Hand-offs.** `consumed:` archived on `0` and `3`; the stop kind read from the first line; `stopped: budget`.
- **By party.** graphscene: `pause_requested(pending)`. devscene-flow-host: the run driver, tables, per-flow stores, pins, a table check in `core_agreement.py`. devscene: watcher readiness for any engine, `next:`, the consumed archive, first-line stop kinds, `budget`, `HR_FLOW_HOST_DRIVER`, the bundle's draft-withhold rule retired after pins.
```

---

## 3. Function nodes

Only nodes route: a hook's exception ends the drive as status `2` (`02 → §1`). Binding by name follows the hook pattern (`02 → §3`; `06 → §2`). Calls must not spend the dispatch cap (`02 → §1`). The flow host runs unsandboxed; gates have `bwrap` on Linux and in jobs but nothing on macOS, and the dev server has no route anywhere (`02 → §7`).

**Text for #504**

```markdown
**Settled (research branch `chore_run_phases_graph_research`):**
- **graphscene.** A `function` node kind: `{"kind":"function","function":<name>,"args"?,"heartbeat"?,"outcomes","skip"?,"before"?,"after"?}`, names in `vocabulary.functions`; `FunctionNode`, a `Call` action, `awaiting: "call"`; graph `formatVersion` 6 (with `atomicWithPredecessor`) and walk JSON v3 ship together. A `FunctionHost` (`provides`, `async run`) passed to `start_run` / `continue_run` and checked before the walk is touched. Calls share `execute_set`, `AttemptBook`, after-hooks and edges; STOP and PAUSE are asked before each call or launch; a node flagged `atomicWithPredecessor` skips PAUSE and the boundary time check, never STOP. Calls spend no dispatch cap and write `CallRun` sink rows. Expected results are declared outcomes; `infra` only when a retry is safe; `undelivered` from a call is a defect. An optional per-node `maxAttempts`. The contract (one effect, check before act, repeatable, cancellable, waits sliced into `pending`) goes into the README.
- **devscene-flow-host.** A function table with a dev-time binding check; scripts and trusted paths from the main checkout only; records for resources spanning nodes, torn down by the exit act on a halt or pause; agent returns recorded for the Done summary; a keyed `Observations.flush`.
- **devscene.** The screen's `park` re-issue rule; `verdict` reads the host's return object; E.2 ordered by test id.
- **Not settled.** The dev server (every host) and the gate worker (macOS) have no sandboxed route from the unsandboxed host. Before Phase E or G moves, the maintainer picks one: **R1** a dispatch node starts them detached inside an agent session's sandbox; **R2** each `qa-tester` starts and stops its own server (gates not covered); **R3** a host-side sandbox (`srt` or `bwrap`) with a shared loopback, unmeasured on macOS; **R4** Phase E seeded `[-]` headless until R3 lands. R1 and R2 move these steps off function nodes, which this item decided on 2026-12-01, so choosing either reopens that decision for those steps: the maintainer's call. R3 and R4 stay within it.
```

---

## 4. Commit, push and ledger tick

Nodes win on routing, not durability: planning's commit hooks re-run after a crash but cannot park, retry or route (`03 → §1.3`, `§2`; `06 → §3`). Push is a second effect, so it is its own node. The maintainer settled that the guard stays and the run detects a workflow change before pushing (`03 → §1.2`, `§4.2`).

**Text for #504**

```markdown
**Settled (research branch `chore_run_phases_graph_research`):**
- **Where.** Every commit and push is a function node: `commit` (the wrapper without `--push`), then `push`. Hooks stay only for effects whose failure is a defect. Planning's commit hooks become nodes when planning joins the run driver; `plan-round-partial` stays an exit act.
- **One commit.** `commit-on-branch.sh` gains `--flip <id>` on every front-end form but `ledger` / `ledger-flip`. The commit that makes a phase's last artifact durable carries the flip; a phase with no closing artifact flips alone. Refused on `[-]`, a missing entry, and on `--unit task` / `review_item` while the index keeps a `[ ]`. Convergence: `ui-test-plan --flip P2`, `task-plan --flip P3`.
- **Wrapper, also.** `--require-work`; a front-end exit for the ref-lock case (an `infra` retry); `pushed:` values `gone` (stop) and `refused` (fail); `--with observations`; `ledger_flipped:` in the return block; `--unit doc` for the docs engine's checklist and the docs phase's target list, with a closed-but-skipped marker; an artifact kind for a clean stop's partial QA evidence.
- **Push.** The guard, the credential refusal and the watcher's failure on a refusal record are unchanged. A shared helper (send set plus the `HR_REMOTE_WORKFLOWS_DIR` match), used by `push-branch.sh` and the `push` node, detects a workflow change first: the commit stays local and the run parks for a supervised hand push.
- **Pause.** A generic node flag, `atomicWithPredecessor`, on every commit node. STOP and PAUSE are asked before each call or launch; a node flagged `atomicWithPredecessor` skips PAUSE and the boundary time check, never STOP. It has one unflagged predecessor, so PAUSE waits at most one node; the time check budgets the pair. In the unit loop that predecessor is `advance`, so the flag does not make a unit atomic (see Driver shape).
- **By party.** graphscene: the flag and its static check. devscene-flow-host: commit, push and restore callables; `commit_points.py` reads the return block; `PlanningHooks` retired; the planning graph and `core_agreement.py`. devscene: the wrapper, `unit-commit-lib.sh`, `push-branch.sh`; `autonomous_pause_and_ledger.md` §1.2 / §1.6, Override G, commit points 9, 16, 18 and the "never escalated" sentences.
```

---

## 5. What replaces the orchestrator's judgement

Fork 04 found seven duties carrying judgement; the run records show `context_notes:` carried run-time rulings a plan cannot hold (`04 → §1`). The only real run mode is prose that would not parse under this grammar, so it fails open and a pre-launch warning catches it (`04 → §2`).

**Text for #504**

```markdown
**Settled (research branch `chore_run_phases_graph_research`):**
- **Seven duties carry judgement, not two.** Besides run mode and observations: `context_notes:` → answered pairs appended by origin to the blocked unit's next dispatch, standing rulings appended verbatim (between untrusted-input markers) to the index `## Context`, `layer-implementer` reading ticked siblings' `**Deviations from plan:**`; ask-vs-assume on a `blocker` → the writer and implementer contracts, the driver always parks; the Should Fix prefix → a `_(nature: structure)_` tag from `user-review-fix-plan-writer`; QA ship order → test id; the digest → verbatim, "carries beyond this branch" written `not assessed (script-built digest)`.
- **Run mode.** `- <id>: off`, ids `parity` / `architecture` / `qa` / `docs`, exact, lower case. Other bullets go under `ignored:` as `unknown id <word>` or `not addressed to the run`; non-bullet lines stay out. Parser `records/run_mode.py` in `devscene-flow-host`, called by the ledger-creation node and by the walker in place of `--skipped`. An inbox or `doctor` check warns on a section with no honoured id.
  **Superseded 2026-12-04 (`chore_remove_run_mode`).** The maintainer removed the run mode rather than giving it a fixed format. The `- <id>: off` grammar, the `records/run_mode.py` parser, its use in place of `--skipped`, the pre-launch warning and the `- entry: supervised` key adopted under item 8 are not built; a run's skips come only from `phases.*` and `remote-skipped:`.
- **Observations.** Optional on every outcome of 17 agents (not `prompt-injection-reviewer`): `{category, problem, evidence, cost}`, six categories, no `optimization`. The host keeps two per return, appends them to the intake file when the return is read, and the next commit node stages it.
- **By party.** graphscene: nothing. devscene-flow-host: `records/run_mode.py`, `host/node_sessions.py`, `host/agent_prompts.py`. devscene: `run_mode_instructions.md`, `untrusted_input.md`, the observations and digest instructions, `unit_loop_core.md` (UR-A), core E.2, 17 agents and schemas, the task-prompts README, both watchers, both `flow-walker.sh` copies.
  **Superseded 2026-12-04 (`chore_remove_run_mode`).** `records/run_mode.py` and `run_mode_instructions.md` are not owed: the run mode was removed (see **Run mode.** above).
```

---

## 6. Run-time-sized loops and parallel sets

GraphScene runs only fixed sets keyed by node id, and asks PAUSE once per set (`05 → §1`, `§3.3`). The parallel set reuses the round's join, with subgraph members so existing checks run unchanged (`05 → §3.3a`); siblings finish before a held member routes (`06 → §5.1`).

**Text for #504**

```markdown
**Settled (research branch `chore_run_phases_graph_research`):**
- **Per-entry loops need no new construct.** `pick` (function) → `implement` (dispatch) → [`review`, capped at 5] → `advance` (function) → `commit` → `pick`; the entry is the index's first `[ ]`, the layer a counter. `prohibited`, `already_passing` (G.4 only) and `blocker` route as `unit_loop_core.md` says. `pick` fails `agent` if a commit ran and the entry is still `[ ]`. The wave loop is the same pattern one level up.
- **graphscene: `each` rounds.** A round may declare `each: { items, graph }` instead of `gates`. Items come from an `ItemHost`, fixed when the round opens; zero items pass. Each member is an instance of a subgraph declared in the same document under `subgraphs`, sharing the vocabulary, with its own `start`, `counters`, `nodes`; its terminal returns the member's outcome. A held member takes the round's declared edge for it. `item` keys dispatches, calls, records, launches, hooks and attempts. One nesting level. These features bring graph `formatVersion` 7 and walk JSON v4, which holds `items` and a nested `WalkState` per item; they land with Phase E, after the function node.
- **Signals.** Inside `each` rounds STOP, PAUSE, the cap and the time check apply per launch. STOP and PAUSE are asked before each call or launch; a node flagged `atomicWithPredecessor` skips PAUSE and the boundary time check, never STOP. A member stopped before its commit restarts on the next drive.
- **Exclusivity.** `exclusive: [<resource>, …]` on any node, declared in `vocabulary.resources`. A node launches only when all its resources are free. In-process; the wrapper's compare-and-swap is the backstop. QA tests take `["browser"]`, commits `["tree"]`.
- **Join and check.** A wave-end check node writes a fix index mapping failing paths to owners; the fix loop walks it.
- **By party.** graphscene: `each`, `subgraphs`, `ItemHost`, `item`, per-launch clearing, `exclusive`, walk v4, the held-outcome and interface checks. devscene-flow-host: item sources, `pick` / `advance` / `next_wave` / check callables, the progress guard, the member clause in `_usable`. devscene: unit-loop, QA and docs-phase instructions become graph text and prompts; owned-path staging waits for waves.
```

---

## 7. How the five answers fit together

A commit node is a function node; commit exclusivity is a set rule; hand-over rests on the committed tick. Each resolution is Inference.

### 7.1 The resume rule

| Fork | Position |
|---|---|
| 01 | Live walk under four conditions; else a pin whose commit is an ancestor of `HEAD` with evidence paths unchanged; else rebuild. A pin with an in-flight set member goes to `Walker.start` (`01 → §3.4`). |
| 03 | Any restore discards the live walk; publish, restore if dirty, pin only when it **equals** `HEAD`, else rebuild (`03 → §5`). |
| 05 | Every still-`[ ]` member of an open `each` round restarts on each new drive; claims fork 01's pin, cited as equality (`05 → §4`). |

**Evidence.** The watcher commits after every session (checked), so equality never holds on a resume (`reviews/01 → MF1`). The flag does not close the gap inside a unit: STOP applies before it, and in the unit loop its predecessor is `advance`, so PAUSE and the time check can fall after any `implement` or `review` with the tree dirty (`05 → §3.1`). The live walk needs the watcher's reset to delete walk files; that it cannot hold in an `each` round, where members sit at different nodes, is this synthesis's Inference.

**Resolution.** Fork 03's order, fork 01's ancestry and evidence test, and fork 05's member clause in place of fork 01's whole-pin `Walker.start`. The live-walk exception is dropped, and the redo cost is accepted (option c). **The cost, plainly:** a clean stop or a crash anywhere inside a unit before its commit re-runs the whole unit, every layer's `layer-implementer` and, in `R3`, up to 5 implement and review iterations; those dispatches are spent twice. Commit-safe stops would need either a partial commit without the tick, against the one-commit decision, or a flag over the whole unit, which defers PAUSE by a whole unit. Mitigation: the time check at `pick` budgets the whole unit, so time stops mostly land between units; a user PAUSE or the 240-minute self-pause mid-unit pays the redo. In exchange, the host never needs to learn of a watchdog reset. The rule is in §2's text.

**Superseded by the maintainer (§12, item 2).** PAUSE and the time stop are honoured only at a clean boundary, right after a commit node; inside a unit they wait for its commit, as `autonomous_pause_and_ledger.md` does today. Only a crash or a kill pays the redo described above.

### 7.2 Observations flush

Fork 01 keeps the end-of-drive flush (`01 → ## Dependencies`); fork 04 appends per node and stages with the next commit (`04 → §3`). Checked: today's flush runs once, at the end of a drive. **Resolution: fork 04's.** A kill then loses only nodes whose commit never landed, not the whole drive. Fork 02's keyed flush is required (`02 → §6`).

### 7.3 Subgraph declaration

Forks 01 and 05 declare subgraphs in the same document, not by flow id (`01 → §2.1`; `05 → §3.3a`). Fork 06 recommends the inlined family, a nested position under a stable key (`node`, or `node:member-key` in a set), because separate executions need a server (`06 → §6.2`). **Resolution: same document, inlined.** GraphScene gains a subgraph instance as an `each` member, the generic parallel-subgraph capability. A single-instance `subgraph` node on the same declaration is generic too, but no DevScene phase needs it (fork 05 does not propose it, `05 → §3.3a`, though `01 → §2` reads it so), so it waits; a by-flow-id reference waits for cross-file reuse. Phase sequencing stays flow-host code.

### 7.4 Exclusive resources

Fork 05 declares one name (`05 → §3.4`); fork 06 a list, as Argo replaced `mutex` with `mutexes` (`06 → §5.3`). **Resolution: a list.** It is cheap now and costly after the formats ship. All-or-nothing launch avoids deadlock.

### 7.5 The node flag and the stopping rule

`atomicWithPredecessor` (fork 03) and `holdSignals` (fork 05) are one flag (checked). Fork 05's per-launch clearing and the flag compose: a member's commit launch skips PAUSE and the time check; STOP applies (`03 → §2.1`; `05 → §3.3`). Fork 02 wants the same on function nodes (`02 → ## Dependencies`). **Resolution: one flag, fork 03's name and limits.** STOP and PAUSE are asked before each call or launch; a node flagged `atomicWithPredecessor` skips PAUSE and the boundary time check, never STOP. The decided rule still stops at a node boundary; the one before a flagged commit is not eligible, a deferral of at most one node (`03 → §2.1`). The flag saves a stop between finished work and its commit, not a stop inside a unit (§7.1).

### 7.6 Push node, pre-push check, refused push

Forks 03 and 06 agree push is its own node (`03 → §2`; `06 → §3`). Fork 06 parks on a refusal (`06 → ## What transfers`), and fork 01 says fork 03 does (`01 → §3.6`). **Resolution: the maintainer's view.** A refusal still fails the run; only the pre-check's detection parks; a credential hit never parks (`03 → §4.2`).

### 7.7 Other conflicts

| Conflict | Resolution |
|---|---|
| One map node with `max_concurrency` (`06 → §5.1`), or a cursor loop plus `each` (`05 → §3.1`). | Fork 05's: a blocker escalates at once. `maxConcurrency` stays a later option. |
| Docs phase: `--artifact doc` (`03 → §3`) or a target list via `--unit doc` (`05 → §3.1`). | Fork 05's: the progress guard needs a box. |
| A non-retryable failure class (`06 → §2`) or declared outcomes with `agent` unretried (`02 → §4`). | Fork 02's; the name stays open. |
| Dev-server teardown in the host's exit act (`02 → §6`) or a generic teardown node (`06 → §2`). | The exit act now; a teardown binding later. |
| Walk format: `awaiting: "call"` (`02 → §2`) and `each` members (`05 → §4`). | Two bumps in delivery order: walk v3 with the function node, v4 with `each`. |
| Graph format: `formatVersion` 6 (`02 → §2`); `each`, `subgraphs`, `exclusive` change the key set again. | 6 with the function node and flag, 7 with `each`. Old walks are rebuilt. |
| A clean stop commits QA files (`05 → §3.3`), with no QA artifact kind (`scripts/lib/unit-commit-lib.sh:496-576`, checked). | Add the kind. |
| The dispatch-additions record before each flip (`03 → ## Dependencies`). | Goes away headless (`02 → §6`, `## Dependencies`). |

---

## 8. Findings against #504 as written

| #504 says | The research finds | Fork |
|---|---|---|
| Two duties need judgement | Seven | `04 → §1` |
| The format, "the sample prompt" and the instructions change together | No sample task prompt exists; the one real run mode would not parse | `04 → ## How this was researched`, `§2` |
| Flushing at the end of every drive, "so a pause loses nothing" | A kill loses the drive's observations | `04 → §3` |
| Planning's commits are in hooks | Convergence is up to four commits, `P2` flipped before its artifact | `03 → §1.3` |
| A commit node, "or a hook if hook failures can route" | They cannot | `02 → §1`; `03 → §2` |
| Both wrapper calls are idempotent | `--unit task` on an open entry with an empty diff commits the index alone | `03 → §1.1` |
| "Park on a refused push" | A refusal fails the run; settled: pre-detect and park | `03 → §1.2`, `§4.2` |
| Dev server and gate worker are function nodes | No sandboxed route: dev server everywhere, gates on macOS | `02 → §7` |
| The watchdog restores the last checkpoint | Tracked paths only; untracked files reach the next commit | `05 → §4` |
| A time check before each node | `pause_requested()` takes no argument | `01 → §3.6` |
| "Each phase must keep … the `MAX_TOTAL_DISPATCHES` counter" | The 800 cap spans A–D in one session | `01 → §3.3` |
| `## Not in scope here` | Silent on the engines' manual entry point | `04 → §4` |

---

## 9. Cross-fork risks

1. **Two unenforced contracts carry the resume rule**: every driver commit touches an evidence path, and every entry rule reads its partial-commit artifacts. Breaking either mis-resumes silently; each per-phase issue should test both (`01 → §3.4`).
2. **Removing untracked files**: see §10 Q5. **Leftovers under `<stateDir>/`** survive the restore; a half-written findings file may be staged by the next `--findings` commit.
3. **The unsandboxed host runs every callable**; trust inputs must come from the main checkout (`02 → §5`, `§7`).
4. **Shared working copy.** `exclusive` serialises commits but one member's commit still stages another's files; owned-path staging must precede waves (`05 → §2`).
5. **Nested walk state and per-launch clearing** are unbuilt (`05 → ## Fork verdict`).
6. **Park rate** may rise with ask-vs-assume in agents (`04 → ## Open questions`).
7. **Injected text** may reach a committed observation (`04 → §3`).

---

## 10. Open questions for the maintainer

Answered on 2026-12-01, except the manual entry point (item 3): see §12.

1. **Sandbox route for the dev server and macOS gates: R1, R2, R3 or R4** (defined in §3's text). Fork 02 leans R3, with R4 and R1 meanwhile; R1 and R2 reopen a decided item. Does Phase E run headless before then? (02)
2. **Dispatch caps**: one counter across A–D, or one per row? (01; 02: calls do not count)
3. **Retire the autonomous engines' manual entry point**, so the `*_autonomous.md` forks can go? (04)
4. **A pause during a gate round**: stop the worker or leave it (#425)? (01, 02)
5. **Removing untracked files on restore**: allowed in a run copy? (03, 05)
6. **Pre-push scope**: workflow prefix only, or the protected set too? (03)
7. **A graph changed between pause and resume**: new graph, or the old one? (06)
8. **Smaller choices**: fix the screen's `park` re-issue or accept a duplicate (02); a failure-class name beside `agent` (02, 06); a scoped digest node for "carries beyond" (04); `- entry: supervised`, two observations per return, reviewer categories (04); per-test QA browsers as a counted semaphore, and whether lock-step is enough until waves (05); a `StateStore.snapshot` for adopters, and fresh loop budgets after a rebuild (01); the `flow progress <id>` body line (03). Two wave questions (finished but uncommitted members on a mid-wave kill; a failure on a path no member owns) go to the waves session (05).
9. **Owed real-run checks**: a remote job cut between work and commit; a task editing `.github/workflows/`; how much the pin rule redoes (01, 03).

---

## 11. Verdict

The five recorded decisions hold, with one exception: the dev server, and the gate worker on macOS, cannot be function nodes until a sandbox route is chosen, so R1–R4 is the first decision owed. GraphScene gains five generic features: the `function` node (with `FunctionHost` and `CallRun` rows), `each` rounds with subgraph members, a list-valued `exclusive`, the `atomicWithPredecessor` flag and `pause_requested(pending)`, plus a per-node `maxAttempts`. A stop inside a unit re-runs the unit, a cost accepted for a simpler resume. The resume rule now has one form: publish, restore, continue from a pin whose evidence is unchanged, else rebuild from the ledger. #504 under-counts the judgement duties and misstates three facts (§8). Confidence is high on today's behaviour, cited to the line, and medium on the resume rule and nested walk state, which no run has exercised.

## 12. Decisions taken 2026-12-01

The maintainer's answers to §10, recorded in #504 the same day.

| §10 item | Decision |
|---|---|
| 1. Dev server and QA | A headless run skips QA: Phase E is seeded `[-]`, the Done summary says QA did not run, and the docs say so. QA runs in terminal-started flows, inside their session's sandbox. Nothing the run wrote runs unsandboxed. The headless gate worker on macOS stays open; the lead is a macOS arm of `launch-sandboxed-gates.sh` on `sandbox-exec` (R3, unmeasured). |
| — Redo cost (§7.1) | Today's rule stays: PAUSE and the time stop wait for the unit's commit. |
| 2. Dispatch caps | The session-wide `MAX_TOTAL_DISPATCHES` is dropped, and the cap-pressure trip-wire with it. Each loop keeps its own cap; per-entry loops are bounded by their index and fork 05's no-tick guard. |
| 3. Manual entry point | Kept for now. Whether the orchestrator is needed in any mode is still under discussion. |
| 4. Pause during a gate round | Stops the worker's process group. |
| 5. Untracked files on restore | Removed, outside the state dir, in a run copy only. |
| 6. Pre-push scope | `.github/workflows/` only; the sandbox already refuses writes to the protected set. |
| 7. Graph changed between pause and resume | The new graph is used; the saved walk is discarded and rebuilt from the ledger. |
| 8. Smaller choices | Screen `park` checks before acting; the script-built digest drops "carries beyond this branch"; `- entry: supervised` adopted; two observations per return; QA testers one at a time until waves; `StateStore.snapshot` deferred until an adopter needs it; loop budgets rebuilt from round files; no `flow progress` body line. |
| 9. Owed real-run checks | Not decisions; they go to the per-phase issues. |

## Review response

- **MF1:** applied, option (c). The flag does not cover a unit, because `advance` precedes the commit (checked against `05 → §3.1`). §2's text, §7.1 and §7.5 now say that a clean stop inside a unit commits nothing of the unit and keeps the last pin. The cost is stated: the whole unit re-runs, every layer's implementer and up to 5 `R3` iterations. The time check budgets a unit at `pick`.
- **MF2:** applied. §3, §4, §6 and §7.5 carry one sentence: PAUSE and the time check are skipped before a flagged node, STOP never is.
- **SF1:** applied. The restore clause is replaced as proposed (`devscene.config.json:10` and `unit-commit-lib.sh:521-523` checked), and the leftover-file case is in §9.
- **SF2:** applied. R1–R4 are defined in §3's text block. R1 and R2 are labelled as reopening the decided item, which is the maintainer's call. §10 Q1 points to the block.
- **SF3:** applied. Lock-step, fresh loop budgets and the body line are in Q8, and the two wave questions are deferred. `ledger_flipped:` is added to §4's text.
- **SF4:** applied. The walk-format and graph-format rows are separate. Walk v3 and graph v6 ship with the function node and the flag; v4 and v7 ship with `each`, as §6's text says.
- **SF5:** applied. The four citations are fixed: `02 → §6`, `unit-commit-lib.sh:496-576` (checked), Inference for the `each` claim, and `04 → ## How this was researched`.
- **NtH1:** applied. §11 names `FunctionHost`, `CallRun` and `maxAttempts`.
- **NtH2:** applied. #504's sentence is quoted.
- **NtH3:** applied. Risk 2 is now a pointer to Q5.
- **NtH4:** applied. The text now says the precedent "would not parse under this grammar".
- **NtH5:** applied. §7.3 is cut to prose, §7.7's rows are tightened, and §10 Q1 points to §3. The body is under 4,500 words.
