# Run phases on graphs research — Function nodes

**Who reads this:** the maintainer settling #504 → `## Decide first` → **Function nodes**, and whoever plans a per-phase issue that puts a deterministic step on a graph. **It owns:** the function node's declaration, how a host binds the callable, how its result enters GraphScene's failure, retry and edge rules, the node contract stated generically, and an inventory of the deterministic steps #504 names. **It does not own:** commit nodes and the ledger tick (fork 03), the run-mode format (fork 04), run-time-sized sets, joins and exclusivity (fork 05), or phase sequencing (fork 01).

## How this was researched

**Date and route.** 2026-12-01, on branch `chore_run_phases_graph_research`, cut from `dev` at `11cb8c03`. I read:
- issues #504, #425 (with its comments) and #494;
- `graphscene/src/graphscene/` and `graphscene/README.md`;
- `devscene-flow-host/src/devscene_flow_host/` and `tests/core_agreement.py`;
- the scripts each step runs, and each step's instruction documents.

Nothing was run. Web sources were retrieved on 2026-12-01. The revision also read the proposed decisions of forks 01, 03 and 05.

**Three kinds of statement.** **Documented**: a source states it (`path:line` on this branch, or a URL). **Inference**: my own conclusion. **Unverified**: no source I checked states it.

**Searches that found nothing.** Two fetches of LangGraph's durable-execution pages had no text on idempotency, so LangGraph is not used. Prior art is fork 06's.

## 1. What GraphScene has today

- **Three node kinds, and an agent is required.** `NodeKind = Literal["dispatch", "round", "terminal"]` (`graphscene/src/graphscene/model/flow_graph.py:15`; `graphscene/src/graphscene/schemas/flow-graph.schema.json:235-237`). A dispatch node requires `agent` and `heartbeat` (`flow-graph.schema.json:331-338`).
- **Host-bound names exist: hooks and predicates.** A graph declares `vocabulary.hooks` (`flow-graph.schema.json:47-52`). An undeclared hook name is refused (`graphscene/src/graphscene/engine/vocabulary.py:3-4`). Run mode asks `HookHost.provides` for each one before the walk is touched (`graphscene/src/graphscene/engine/run_loop.py:186-198`). A predicate the host "cannot answer" is a `Refused` (`graphscene/src/graphscene/engine/transitions.py:153-155`).
- **A hook failure cannot route.** "An exception out of a hook propagates unchanged" (`graphscene/README.md:16`). The planning hooks raise `CommitPointError` on any wrapper exit other than 0 or 3 (`devscene-flow-host/src/devscene_flow_host/host/commit_points.py:12-15`). The driver turns it into status `2`, a fault (`devscene-flow-host/src/devscene_flow_host/commands/planning_driver.py:13-14`). **Inference:** this is why deterministic steps belong on nodes.
- **The failure rules a function node shares.** `Failed("agent")` is recorded at once as `failure_outcome`. `Failed("infra")` is retried up to `max_attempts`. `Failed("undelivered")` is re-dispatched without spending an attempt (`graphscene/src/graphscene/engine/attempts.py:8-19`). The harness's `failure_outcome` is `"error"` (`devscene-flow-host/src/devscene_flow_host/host/planning_run.py:94`), routed to `<escalate>` (`scripts/flows/task_plan_writing.graph.json:12`, `:55`). `max_attempts` is one value for the whole run (`graphscene/src/graphscene/model/run_control.py:39`).
- **Every launch counts as a dispatch.**
  - `execute_set` calls `counter.increment()` per run (`graphscene/src/graphscene/engine/set_execution.py:155`).
  - `clear_set` checks the whole set's size against `dispatch_cap` (`graphscene/src/graphscene/engine/safety.py:42-50`).
  - `Launch` carries `agent: str` (`run_control.py:78-90`).

  Yet a gate run must "increment no counter" (`plugin/instructions/plan_orchestration_instructions_core.md:554`), and a ledger flip costs "**zero** dispatches" (`plugin/instructions/autonomous_pause_and_ledger.md:330`).

## 2. The declaration

**Proposed (Inference):** a fourth node kind, `function`. It works like a dispatch node, but a named host callable runs it instead of an agent.

```json
"vocabulary": { "functions": { "create_ledger": {}, "gates_wait": {} } },
"nodes": {
  "ledger": {
    "kind": "function",
    "function": "create_ledger",
    "args": { "engine": "task" },
    "heartbeat": "[setup · ledger] → create_ledger",
    "outcomes": {
      "created": { "to": "ledger_commit" },
      "present": { "to": "ledger_commit" },
      "error":   { "binding": "<escalate>", "reason": "error" }
    }
  }
}
```

| Field | Rule | Grounds |
|---|---|---|
| `kind` | New enum member, with its own `if/then` branch. | Unlisted kinds fall into `dispatchNode` (`flow-graph.schema.json:240-246`). |
| `function` | Required. A `vocabulary.functions` name. | The hook-name check (`vocabulary.py:112-121`). |
| `args` | Optional. String values, stored and never read. | As for `promptSource` (`flow-graph.schema.json:368-372`). |
| `heartbeat` | Optional. Rendered by the host. | §7. |
| `outcomes`, `skip`, `before`, `after` | As on a dispatch node. | Phase gating keeps working. |

**Model (Inference).**
- `FunctionNode` and `Vocabulary.functions`.
- A walk action `Call(node, function, args, counters, passed)`.
- `awaiting: "call"` (`graphscene/src/graphscene/model/walk_state.py:36`).
- `formatVersion` 6, because the key set changes (`docs/flow-graph-walker.md:162`).

Reusing `Dispatch` with `agent=None` was rejected. The step document (`graphscene/src/graphscene/adapters/walk_json.py:102-104`) and `Launch.agent` would then have to tell the two apart by a null.

## 3. How the host binds the callable

| Route | Verdict |
|---|---|
| **A. A `FunctionHost` protocol**: `provides(name)` and `async run(call) -> NodeResult`, checked for every declared name before the walk is touched | **Proposed** |
| B. Python entry points | Rejected. It adds plugin discovery to a library that keeps no state of its own (`graphscene/README.md:43`). |
| C. A dotted path in the graph | Rejected. The graph would name code, against "`graphscene` never depends on it" (`graphscene/README.md:54`). |

**Why route A (Inference).** It is the hook pattern. `start_run` and `continue_run` gain `functions: FunctionHost | None`. A graph that names a function when no host was passed raises `ValueError` with the store unread, as an unprovided hook does (`run_loop.py:191`).

**How "bound" is checked.** The `graphscene` CLI loads graphs with no host (`graphscene/src/graphscene/facade/cli.py:1-25`), so it cannot check. Instead:
- at drive time, `provides` checks each name;
- at dev time, a flow-host check beside check 10 (`devscene-flow-host/tests/core_agreement.py:14-16`) confirms every name in `scripts/flows/` is in the function table.

**Why a separate protocol.** `ClaudeExecutor` raises `LookupError` for a node with no agent contract (`devscene-flow-host/src/devscene_flow_host/host/claude_executor.py:18-25`). A call has no session and no usage record.

## 4. Results, failures and retries

**Proposed engine changes (Inference):**

1. **One path.** `execute_set` runs `Dispatch | Call`. A `Call` goes to `FunctionHost.run`. The same `AttemptBook` settles it, `Walker.next` records it, and its after-hooks run.
2. **Boundaries and budget.** STOP and PAUSE are asked before a call, so every function node is a boundary. The cap and `counter.increment()` count `Dispatch` members only.
3. **A separate sink row.** The sink gets a `CallRun` row. The host pairs a `Launch` with a usage record (`claude_executor.py:4-8`), and a call has no usage record.
4. **Failure classes.**
   - `infra`: the effect did not happen, or it happened and a re-run will detect it.
   - `agent`: a retry is useless. It is documented as "the node's own reported failure" (`graphscene/src/graphscene/model/execution.py:20`).
   - `undelivered` from a call is a defect (`execution.py:21-23`).
5. **Expected results are outcomes.** A refused push, a protected branch, nothing to commit, or a park written is a `Completed` with a declared outcome. Step Functions does the same: `Catch` matches an error by name and moves to `Next` after `Retry` is exhausted (https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html, **Documented**).
6. **An exception from `run` is a defect** and propagates (`execution.py:13-14`).
7. **Attempts are run-wide.** `max_attempts` (`run_control.py:39`) applies to every node. E.0's "at most 3 total attempts" (`plan_orchestration_instructions_core.md:430`) matches it only because the default is 3. **Proposed:** an optional per-node `maxAttempts`, a generic feature for dispatch and function nodes alike.
8. **Timeouts already apply.** `run_timeout_seconds` bounds every run `execute_set` starts, and settles an expiry as `infra` (`run_control.py:42`; `execution.py:25-28`).

## 5. The contract, stated generically

Proposed for GraphScene's model docstring and README. It names no DevScene meaning.

1. **One effect.** A call makes at most one change that outlives it and that the host's restore of its working state does not undo. Preparation that a re-run overwrites is not an effect.
2. **Check before act.** If the effect is already in place, the callable returns the outcome it would have returned after acting. Where the graph must tell the two cases apart, it returns a distinct declared outcome instead.
3. **Repeatable.** By 1 and 2, a retry, a resume or a rebuilt walk leaves the same result as one run.
4. **Failure classes** as §4 states: `infra` only when a retry is safe, an outcome for anything routed, and never `undelivered`.
5. **Cancellable.** On `CancelledError` the callable releases what it holds and re-raises. A cut effect is either atomic or detectable by rule 2.
6. **Bounded by slicing.** A wait returns a declared non-verdict outcome (`pending`) within one slice, and the graph loops it back to the same node. This is Airflow's `reschedule` mode, where a sensor "takes up a worker slot only when it is checking" (https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/sensors.html, **Documented**).
7. **Inputs are named, not remembered.** A call never touches the walk state. Its inputs come from `Call.args`, from host records, from the tree, or from member results the engine passes after a join (§6, E.2).

**"One effect" in this harness (Inference):**
- An uncommitted file is preparation, not an effect. The watchdog restores the last committed checkpoint (`scripts/autonomous-watcher.sh:5184-5186`).
- A commit or a push is an effect. "A landed commit is never repaired" (`autonomous_pause_and_ledger.md:342-347`). Fork 03 owns both.
- A started process or a park file is an effect.
- A read that picks an outcome is a **router**: it has no effect and several outcomes. G.0, the screen's `plan` and §1.8 each pick one of three or more continuations, which a boolean skip predicate cannot do.

**Trust inputs (Documented + Inference).** The flow host runs unsandboxed. "The watcher's planning driver runs outside the sandbox, and an unsandboxed script takes the path of every trust input from a location the session cannot write" (`scripts/lib/harness-run-lib.sh:7112-7115`; see also `harness-runs/lessons.md:81`). So the function table must take its scripts, the `commands.*` strings and every trusted path from the main checkout, never from the run copy's `devscene.config.json` or `scripts/`. `launch-sandboxed-gates.sh` already reads `scriptsDir` this way (`scripts/launch-sandboxed-gates.sh:33-38`).

## 6. Inventory of the deterministic steps

Every row is **Inference** over its cited sources.

**Commits are fork 03's commit nodes and are not repeated here.** That covers:
- per-unit commits;
- review-index commits (A1.5.2, A2.2, B.3, C2.3, E.2, G.3);
- E.1 mark-pass;
- the re-screened edit;
- D.1 statistics;
- the docs engine's per-entry commits;
- ledger flips.

**Not function nodes:** the review sweep (`plugin/agents/branch-reviewer.md:106`) and a unit's test run (`plugin/instructions/unit_loop_core.md:161-171`). Both are the agents' own.

| Step | Source | Effects today | Proposed | Notes |
|---|---|---|---|---|
| Kill switch, STOP | `plugin/commands/branch-start-plan-autonomous.md:52` | none | the host's pre-drive check | already there (`planning_run.py:7-8`) |
| Task prompt / review file present | `branch-start-plan-autonomous.md:56`; `plugin/commands/branch-start-user-review-fix-autonomous.md:56` | a park on a miss | router `present` / `missing` → `<escalate>` | the park is the host's exit act (`devscene-flow-host/src/devscene_flow_host/host/run_exits.py:529-531`) |
| Screen `plan` | `scripts/prompt-injection-screen.sh:49-81` | none (`:50`) | router `clear` / `screen` / `unsafe` | |
| Screen `park` | `prompt-injection-screen.sh:86-121` | writes park, archives questions, removes answers | `screen_park`: `parked` / `discarded` | see below |
| Screen `verdict` | `plugin/instructions/prompt_injection_screen.md:60-65`; `prompt-injection-screen.sh:134-180` | a park on UNSAFE; removes the verdict file | `screen_verdict` per reviewer | the script unwraps an `Agent` frame (`:136-143`); the host holds the return object (`claude_executor.py:36-39`), so the host must write what the script reads, or own the check |
| SAFE pairs | `prompt_injection_screen.md:79-80`; `autonomous_pause_and_ledger.md:114-115` | `  - screened:` lines in the ledger, read back by `plan` (`prompt-injection-screen.sh:61-65`) | the screen nodes return them; the ledger callables write them, as today | a crash before the first ledger write costs a re-screen |
| R0 tree state | `branch-start-user-review-fix-autonomous.md:66` | none | router `clean` / `dirty` → `<escalate>` | |
| Run-mode parse | `run_mode_instructions.md` | none | a pure function inside the ledger callables | the task prompt may be absent in user review; fork 04 owns the format |
| Ledger creation | `autonomous_pause_and_ledger.md:222-235` | file write, then commit | `create_ledger` (`present` if the file exists) | `remote-skipped` comes from the launch prompt (`:227-228`) and becomes a driver argument |
| Re-seed, rounds (user review) | `autonomous_pause_and_ledger.md:237-256` | ledger overwritten each round | `seed_ledger`: `resumed` / `reseeded` / `created` | the check is the header round (`:247-248`); R1's round and R4's QA.0 suffix are routers or host-derived `args` |
| E.0 dev server | `plan_orchestration_instructions_core.md:427-438` | port, long-lived process, log | `dev_server_up` plus a `(port, pid, log)` record | **no sandboxed route** (§7) |
| E.2 verdict, merged index | `plan_orchestration_instructions_core.md:482-498` | index written | join of the per-test set, then `qa_merge_index` | see below |
| Dev-server teardown | `plan_orchestration_instructions_core.md:442`, `:518` | kill | `dev_server_down`; the exit act on a halt **or a pause** | a no-op when nothing listens |
| G.0 round | `plan_orchestration_instructions_core.md:528-550` | none (`:530`) | router `answer_mode` / `fix_loop` / `run_gates` | |
| G.1 gates | `plan_orchestration_instructions_core.md:552-579`; `scripts/run-test-suite.sh:85-111` | detached worker, log, `.verdict` | `gates_start`; `gates_wait` per `--wait` slice, looping on `pending` | ONE RUN PER LABEL is already check-before-act; a slice is ≤ 60 s (`:278`); a no-verdict loop needs no counter (`graphscene/src/graphscene/engine/static_check.py:163-167`) |
| Docs auto-skip | `plugin/instructions/docs_phase_instructions.md:28-30` | none | router `skip` / `run` | |
| Docs catalog run | `plugin/instructions/docs_orchestration_instructions_autonomous.md:57-93` | per-entry commits, parity harvest (`:72`), `INDEX` | router `entry` / `index` / `done`; a harvest function when `phases.parity` is on | its PAUSE becomes the shared boundary check |
| Observations from rules | `improvement_observations_instructions.md:57-108` | append to the intake file | `observe_rules` adds to the host's `Observations` | see below |
| Clarification digest | `clarification_digest_instructions.md:27-81` | keyed append | `write_digest` | already idempotent (`:48`, `:81`) |
| Dispatch-additions record | `dispatch_discipline_instructions.md:76-82` | file | none | empty with no orchestrator; fork 04 owns it |
| §1.8 completion check | `autonomous_pause_and_ledger.md:393-436` | none (`:433-436`) | router `pass` / `unresolved` → `<escalate>` | |
| Done summary | `plan_orchestration_instructions_core.md:683-708`; #494 | session text | `write_run_summary` (rewrites the whole file) | agent-return figures (`:696-697`) must be recorded when the return arrives |

**Screen `park`.**
- The writes go to a `mktemp` sibling, then `mv` (`prompt-injection-screen.sh:97-99`), so a crash leaves no half-written park.
- A duplicate comes from a re-run after a completed park. `plan` reports `unsafe … recorded question_<n>.md` (`:77-78`), and `park` deliberately writes a re-issue. A plain check-before-act would therefore collide with that design.
- Fix: re-issue only when no screen park is newer than the latest answer, or accept the duplicate.
- With three effects, `park` is a candidate to split under rule 1.

**E.2.**
- A `blocked` test writes no file (`:486`), so a tree read cannot tell blocked from not run. The verdict needs the per-test outcomes, from fork 05's join or from host records.
- "Recommended ship order" (`:490`) is a judgement. It needs a fixed order instead: test id, then the per-test order.
- The blocked list feeds D.2 (`:487`).

**Observations.**
- Dispositioned entries are already keyed on a short SHA (`improvement_observations_instructions.md:99`).
- Re-entry already checks whether a trip-wire class is present (`:191`).
- What does not repeat safely is `Observations.flush`, which appends a new timestamped section on every flush (`devscene-flow-host/src/devscene_flow_host/host/observations.py:11-15`). It needs to skip blocks whose key (trip-wire id plus unit, or SHA) is already present.

## 7. Long-running callables and sandboxing

**Long-running (Inference over cited sources).** The gate worker ("`npm test` alone takes about 40 minutes", #425's comment) and the dev server, which lives through Phase E (`plan_orchestration_instructions_core.md:438`).
- **Stall watchdog.** It kills a run after `STALL_KILL_SECS=2700` seconds without output (`autonomous-watcher.sh:1585-1593`). Each `gates_wait` slice prints a heartbeat.
- **Pause and job time.** PAUSE is honoured only before a set (`safety.py:3-10`), so slices bring pauses and the job-time check back to a boundary within 60 s. Whether a pause also stops the worker stays #425's open question.
- **Remote job boundary.** `.verdict` is machine-local, so a new job re-runs the round.
- **Lost walk.** The dev server needs a record outside the walk state.

**Sandboxing, per callable.** The flow host is unsandboxed (`harness-run-lib.sh:7112-7113`, **Documented**), and both callables run code the run wrote.

- **Gates.**
  - On Linux and in GitHub jobs, `launch-sandboxed-gates.sh` builds its own `bwrap` sandbox (`scripts/launch-sandboxed-gates.sh:10-19`), and a function node can call it.
  - On macOS the launcher answers `in-session` (`:67`). Today the gates run in the orchestrator's session sandbox, and no host-side route exists.
  - `srt`, the CLI of `@anthropic-ai/sandbox-runtime`, "runs a command sandboxed with no Claude credential" (`docs/sandbox-verification.md:1017`). It has been measured only on GitHub's Ubuntu runners (`:1017-1031`). On macOS it is **Unverified**.
- **Dev server: no route on any host.**
  - The gate launcher runs `--unshare-all` with no `--share-net` (`launch-sandboxed-gates.sh:91-93`), so a `qa-tester` session could not reach a server started there.
  - On Linux the gap already exists: "its dev server and readiness poll cannot meet" (`docs/sandbox-record.md:207`).
  - A usable sandbox must allow a loopback listener that another sandboxed session can reach.

**The consequence.** The first version of this fork said a callable that runs branch code refuses where no sandbox exists. Under that rule:
- `dev_server_up` refuses on every host, so Phase E parks at E.0 in every local run with QA on, or must be seeded `[-]`;
- on macOS, `gates_start` refuses too, so Phase G parks there as well.

Today's macOS runs avoid this only because the orchestrator session owns both, and #504 removes that session. **The recorded decision, that the dev server and the gate worker are function nodes, does not hold for those two steps until a host-side sandbox exists.** Every other function node runs only main-checkout scripts and flow-host code, and is unaffected.

**Routes for the maintainer (Inference):**

| Route | Cost |
|---|---|
| R1. A **dispatch node** starts the server or the gates detached, inside an agent session's sandbox, as the gate worker does today (`plan_orchestration_instructions_core.md:563`) | Two deterministic steps become dispatches. Whether a detached dev server outlives its session on macOS is **Unverified**. On a bubblewrap host a detached process did not outlive its call (`launch-sandboxed-gates.sh:10-12`). |
| R2. **Each `qa-tester` session starts and stops its own server** | One start per test, against "once per run" (`:438`). The qa-tester contract changes (`:410`). The gates are not covered. |
| R3. **A host-side sandbox** (`srt` or `bwrap`) with shared loopback | The right end state, but unmeasured on macOS and for a reachable listener. |
| R4. **Phase E seeded `[-]` headless**, as Override K does for remote jobs, until R3 lands | QA is lost in local headless runs. The macOS gates stay open. |

I lean to R3 as the end state, R4 for Phase E in the meantime, and R1 for macOS gates in the meantime. This is the maintainer's call.

## Proposed decision

- **GraphScene: a `function` node.** Its shape is `{"kind":"function","function":<name>,"args"?,"heartbeat"?,"outcomes","skip"?,"before"?,"after"?}`, with names declared in `vocabulary.functions`. It adds:
  - `FunctionNode`;
  - a `Call` action;
  - `awaiting: "call"`;
  - `formatVersion` 6.

  This follows the hook-name pattern (`vocabulary.py:112-121`).
- **GraphScene: a `FunctionHost` protocol** (`provides`, `async run`), passed to `start_run` / `continue_run` and checked before the walk is touched (`run_loop.py:186-198`).
- **GraphScene: same rules, different budget.**
  - Calls go through `execute_set` and `AttemptBook`, with STOP and PAUSE before each call.
  - The cap and the counter count dispatches only (`plan_orchestration_instructions_core.md:554`; `autonomous_pause_and_ledger.md:330`).
  - Calls produce `CallRun` rows.
  - `undelivered` from a call is a defect.
  - An optional per-node `maxAttempts`.
  - No function node is a round gate or writer, except inside fork 05's subgraphs.
- **GraphScene: the §5 contract** goes into the docstring and README, as executor repeatability already does (`execution.py:30-31`).
- **devscene-flow-host:**
  - a shared function table with a dev-time binding check;
  - trust inputs from the main checkout only (`harness-run-lib.sh:7112-7115`);
  - records for resources that span nodes, torn down by the exit act on a halt or pause;
  - agent returns recorded for the Done summary;
  - a keyed `Observations.flush`;
  - gates through `launch-sandboxed-gates.sh` where it applies.
- **The dev server, and the gates on macOS:** choose among R1–R4 (§7) before Phase E or Phase G moves onto a graph.
- **devscene:**
  - the screen's `park` re-issue rule, or acceptance of the duplicate;
  - `verdict` takes the host's return object;
  - a fixed E.2 merge order;
  - `remote-skipped` as a driver input;
  - the instruction documents keep serving terminal-started flows.

## Dependencies on other items

- **Fork 03.** Assumes commits are function nodes with routed outcomes, as fork 03 proposes. Its "no pause before this node" flag applies to function nodes too.
- **Fork 05.** The screen's reviewer and `screen_verdict`, and each `qa-tester` with its mark-pass, are members of `each` subgraphs. E.2 assumes the join delivers member outcomes, blocked ones included.
- **Fork 01.** Assumes one `FunctionHost` per drive, and that the next drive reads machine-local records (the dev server) and the committed ledger (SAFE pairs), with nothing passed in memory.
- **Fork 04.** Assumes the run-mode parser is a pure function, and that the dispatch-additions record goes away.

## Open questions

- Which of R1–R4 for the dev server and for macOS gates? Does Phase E run headless before a route lands?
- Does `srt` on macOS match the session sandbox, and can a loopback listener in it be reached from another sandboxed session? Only a real run can say.
- Does a pause stop the gate worker (#425)?
- Fix the screen's `park`, or accept a duplicate after a resume?
- Should `FailureClass` gain a neutral name beside `agent`?

## Fork verdict

A function node fits GraphScene with one kind, one walk action and one host protocol, all copied from the existing hook and predicate patterns. Two things #504 does not state are needed. Calls must not spend the dispatch budget. Every expected failure must be a declared outcome, so that it routes instead of ending the drive as a hook exception does today. Most steps already meet the contract through idempotent wrappers. The exceptions are the screen's `park`, the host's observation flush, and E.2, which needs member outcomes and a fixed order. **The decision does not hold as recorded for the dev server on any host, or for the gate worker on macOS.** Both run branch code in an unsandboxed host with no sandbox route, so Phase E would park everywhere and Phase G on macOS. I am confident in the declaration, failure rules and inventory, which rest on code read line by line. The sandbox routes are unmeasured, and choosing among them is the maintainer's call.

## Review response

- **MF1:** applied. §7 is now split per callable: gates have bwrap on Linux and in jobs and nothing on macOS; the dev server has nothing on any host. The consequence is stated (Phase E parks everywhere, Phase G on macOS), R1–R4 are offered with their costs, the verdict is corrected, and the choice is in Open questions.
- **MF2:** applied. The ledger is now named as the durable record of SAFE pairs (`autonomous_pause_and_ledger.md:114-115`; `prompt-injection-screen.sh:61-65`), and the machine-local record is dropped.
- **SF1:** applied. The cause is restated as a re-run after a completed park, not a crash mid-write. The collision with the re-issue, the fix and the three effects are named.
- **SF2:** applied. The defect is moved to `Observations.flush`, with a presence check per key. The existing keys are cited.
- **SF3:** applied. Rule 7 now admits member results the engine passes. E.2 depends on fork 05's join or on host records.
- **SF4:** applied. Trust inputs are added to §5 and to the flow-host decision, citing `harness-run-lib.sh:7112-7115` and `lessons.md:81`.
- **SF5:** applied. Rows are added for R0, the run-mode parse with an absent prompt, the user-review rounds and QA.0, and the docs catalog run.
- **SF6:** applied. §4 item 7 states the run-wide coupling and proposes a per-node `maxAttempts`.
- **SF7:** applied. All the named cuts are made, and the rest of the file is tightened to about 4,000 words.
- **NtH1:** applied. The README is quoted literally.
- **NtH2:** applied. The `srt` evidence is stated as measured on Ubuntu only.
- **NtH3:** applied. §4 item 8 cites `run_timeout_seconds`, and the open question is removed.
- **NtH4:** applied. The citation now points to the `write_park` call (`run_exits.py:529-531`).
