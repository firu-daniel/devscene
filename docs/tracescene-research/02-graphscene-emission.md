# TraceScene research — What GraphScene emits, and what it would have to

**Who reads this:** the maintainer settling #621 → *How data reaches it*, and whoever plans the GraphScene branch that a trace feed needs. **It owns:** an inventory of what GraphScene records and hands a host today, the gaps between that and a trace, a generic emission design with its cost, the comparison of "GraphScene emits" with "the host derives", and the line between what GraphScene may carry and what only the host adds. **It does not own:** the inventory of DevScene's own run records (fork 01), trace products and standards (fork 03), the package map and the bridge's contents (fork 04), or how records reach the branch (fork 05).

## How this was researched

**Date and route.** 2026-12-15, on branch `chore_tracescene_research` (cut from `dev` at `b0917748`). I read `graphscene/src/graphscene/` (`model/`, `engine/run_loop,set_execution,attempts,safety,transitions`, `adapters/state_file,walk_json`), `graphscene/README.md`, `graphscene/pyproject.toml`, `.claude/context/graphscene.md`, the flow host's `host/{node_sessions,claude_executor,run_control,calls,planning_run,loop_run,engine_run}.py` and its other run-mode drivers, `docs/scene-integration-layer-research/{01,02}-*.md`, `docs/paid-team-layer-research.md` and `ROADMAP.md` row 19. Nothing was run. Web pages, retrieved 2026-12-15: Burr's hooks, LlamaIndex's instrumentation, LangGraph's stream modes, the OpenTelemetry trace concepts page and Python's `asyncio` task docs.

**Three kinds of statement.** **Documented**: a source states it (`path:line` on this branch, or a URL). **Inference**: my own conclusion. **Unverified**: no source I checked states it, or sources disagree.

**Searches that found nothing.**
- No `time.`, `monotonic`, `datetime` or `uuid` under `graphscene/src/graphscene/` but the lock deadline (`adapters/state_file.py:84`): the engine reads no clock and makes no id.
- No `HookHost` or `hooks=` under `devscene-flow-host/src/`: run mode runs without hooks (`host/planning_run.py:25`, *"no hook host is passed"*).
- LangGraph's page names no timestamp or step field for `tasks`/`debug` (Unverified; the reference was not fetched).

## 1. What GraphScene hands a host today

Run mode is `start_run` and `continue_run` (`graphscene/src/graphscene/engine/run_loop.py:128-201`). Step mode is `Walker` and the `graphscene` command line. A host sees the walk through six channels.

| Channel | What it carries | When | Source |
|---|---|---|---|
| `Executor.run(dispatch)` | one `Dispatch`: `node`, `agent`, `prompt_variant`, `counters`, `round_number`, `converging`, `closed_round`, `passed` | once per attempt, inside the member's task | `model/execution.py:72-75`; `model/walk_actions.py:75-85` |
| `FunctionHost.run(call)` | one `Call`: `node`, `function`, `args`, `counters`, `closed_round`, `passed` | once per attempt | `model/execution.py:78-102`; `model/walk_actions.py:88-96` |
| `LaunchSink.record(launch)` | `Launch(seq, node, agent, attempt, max_attempts, result, undelivered_strikes)` | after a dispatch's run returns a result | `model/run_control.py:81-99`; `engine/set_execution.py:240-253` |
| `CallSink.record_call(run)` | `CallRun(node, function, attempt, max_attempts, result)` | after a call's run returns a result | `model/run_control.py:102-117`; `engine/set_execution.py:260-265` |
| `HookHost.run(hook, call)` | `BeforeDispatch(dispatch, seq, attempt)`, `AfterDispatch(record, step)`, `BeforeRound(dispatch_set)`, `AfterRound(passage, step)`, `BeforeCall(call, attempt)`, `BeforeEnd(end)` | only for hook names the graph declares on a node | `model/hooks.py:33-84`; `engine/run_loop.py:33-62` |
| The return value | a `RunExit`: `End`, `Stop`, `Interrupt`, `Halt` or `Refused` | once, when the run ends | `model/run_control.py:168`; `engine/run_loop.py:305-321`, `:350-353` |

Plus `RunSignals` and `DispatchCounter`, which GraphScene calls but which carry nothing back beyond a yes/no and a number (`model/run_control.py:64-78`).

**Documented facts a trace consumer would rest on:**

- **Three `Passage` kinds**, `SkipPassage(node, status)`, `RoundPassage(round, number, verdict)`, `LedgerPassage(entry)`: nodes the walk went through without dispatching (`model/walk_actions.py:4-5`, `:51-72`). A `LedgerPassage` is a route edge's `ledger` string, never read by GraphScene (`engine/transitions.py:300-301`). Passages ride on the next action's `passed`; inside a `DispatchSet` each `Dispatch` carries `passed=()` and the set carries them (`model/walk_actions.py:18`).
- **`WalkState` is a position, never a history**, replaced whole on each step (`model/walk_state.py:9-10`); its document is version 3 (`adapters/walk_json.py:63`). GraphScene keeps no step log.
- **`Launch.seq` is the host's number**, taken from `DispatchCounter.increment` when a dispatch starts; a call takes none (`engine/set_execution.py:225-231`). The flow host's counter is `<stateDir>/.dispatch_counter`, reset per drive (`host/run_control.py:17-18`).
- **Attempt numbers are per run-mode call**: each `start_run`/`continue_run` builds a new in-memory `AttemptBook` (`engine/run_loop.py:144`, `:180`; `engine/attempts.py:26`, `:40-45`).
- **A run cancelled with its set, or by a raising sibling, writes no row** though it took its `seq` (`engine/set_execution.py:66-68`).
- **Sinks are synchronous, on the loop thread** (`engine/run_loop.py:69-70`). **GraphScene never logs** (`.claude/context/graphscene.md:11`) and **carries no usage** (`model/run_control.py:15-16`).

## 2. Can a trace be fed from these alone?

A trace, in the OpenTelemetry sense, is spans with a trace id, a span id, a parent span id, start and end timestamps, attributes, events and a status (Documented: https://opentelemetry.io/docs/concepts/signals/traces/). What follows checks each against section 1. The span hierarchy assumed is **run → set pass → attempt**, with passages as events; that hierarchy is my proposal (Inference), not a standard's.

| Trace need | Available today? | Where it breaks |
|---|---|---|
| Run identity | No; `WalkState.flow` names the flow, not the run | The host's, since it calls `start_run` (Inference) |
| Run start and end | Yes, to the host: it awaits `start_run`/`continue_run` and gets the `RunExit` (`engine/run_loop.py:128-201`) | A run that raises returns no exit (`engine/run_loop.py:28-32`) |
| Attempt start | Only through a graph-declared `BeforeDispatch` hook (`model/hooks.py:34-40`) or an executor wrapper | Hooks fire only for names a graph declares (`engine/run_loop.py:33-38`); a feed needing every graph edited is not generic (Inference) |
| Attempt end | Yes: the row arrives with the result (`engine/set_execution.py:237-265`), stamped on receipt | A cancelled run writes no row (`:66-68`) |
| Executor ↔ row link | No: `Executor.run` gets no `seq` or attempt (`engine/set_execution.py:176-179`) | The flow host pairs by a stated, indirect rule — "pairs them on `node`, with equal `result` as the check" (`host/claude_executor.py:4-8`), plus one fallback (`host/node_sessions.py:34-41`); run mode "cannot build" it (`host/claude_executor.py:42-43`); #497 asked about it (`docs/scene-integration-layer-research/02-flow-host-module-map.md:179`) |
| Set pass (parent of a round's gates) | No: `Launch` has no round or pass (`model/run_control.py:87-93`) | Retry passes loop inside `execute_set` (`engine/set_execution.py:128-156`); `BeforeRound` fires once per set (`engine/run_loop.py:251-252`) |
| Retry, backoff, breaker | Partly: a `Failed` row below `max_attempts` implies a retry (`engine/attempts.py:12-18`) | Backoff and breaker state emit nothing (`engine/set_execution.py:145-156`) beyond `undelivered_strikes` (`model/run_control.py:83-85`) |
| Passages | Partly: a lone dispatch's, a call's and the exit's `passed` | A set's `passed` reaches no executor (`model/walk_actions.py:18`); the flow host rebuilds passages from calls and the exit only (`host/planning_run.py:27-29`, `:159-179`) |
| Outcome → next step | Only through `AfterDispatch`/`AfterRound` hooks (`engine/run_loop.py:343-349`) | Same hook objection |
| Cost, tokens, session id | Never in GraphScene (`model/run_control.py:15-16`) | Correct as is (Inference) |

**Inference.** A host can feed a coarse trace today — run span, one span per attempt, error status from the exit — by wrapping its executor for start times and pairing rows indirectly. It cannot see set passes, backoff, a set's passages or the outcome-to-step decisions without hooks in every graph. That is the earlier research's "no event stream beyond run-mode hooks and `LaunchSink`" (`docs/scene-integration-layer-research/01-graphscene-comparison.md:86`; `docs/paid-team-layer-research.md:157-158`), and why lead 5 asks for "an event callback over the passage records" to "feed TraceScene" (`docs/paid-team-layer-research.md:306`).

## 3. How other engines expose this

| Engine | Mechanism | Identity and timing it carries | Composition | Source |
|---|---|---|---|---|
| Apache Burr | Lifecycle hook classes: `PreRunStepHook`, `PostRunStepHook` (sync and async), `PostApplicationCreateHook`, `PreStartSpanHook`, `PostEndSpanHook`, `Pre/PostApplicationExecuteCallHook` | `app_id`, `partition_key`, `sequence_id`, `state`, `action`, `result`, `exception`, `**future_kwargs`; no timestamps in the step hooks' documented arguments | Several hooks passed to `with_hooks(...)`; one class may subclass several hook types. The concepts page says execution order is currently undefined (https://burr.apache.org/concepts/hooks/); the lifecycle reference says nothing on order | Classes and arguments: https://burr.apache.org/reference/lifecycle/ |
| LlamaIndex | `instrumentation` module: a `Dispatcher` emits events and span enter / exit / drop to handlers | `BaseEvent` has `id_` and `timestamp`; events carry `span_id`; `new_span()` gets `id_` and `parent_span_id` | Dispatchers form a hierarchy like `logging`; handlers attach at any level and events propagate upward | https://developers.llamaindex.ai/python/framework/module_guides/observability/instrumentation/ |
| LangGraph | Stream modes on the run call: `values`, `updates`, `messages`, `custom`, `checkpoints`, `tasks` (start and finish events with results and errors), `debug` | Field names for `tasks`/`debug` not given on the page (Unverified) | The caller picks modes; a pull stream, not a callback | https://docs.langchain.com/oss/python/langgraph/streaming |

**Inference from the table.** Burr's `**future_kwargs` and LlamaIndex's typed event classes are two ways to add fields without breaking a handler; GraphScene's frozen dataclasses with a `kind` discriminator (`model/walk_actions.py:7-9`) already give it the second. LlamaIndex puts ids and timestamps in the library, Burr's step hooks pass a `sequence_id` and no time; a synchronous callback fired at the moment of the event can instead be timestamped by its receiver. One protocol over a union of event types, like GraphScene's `HookCall` (`model/hooks.py:82-84`), is a smaller surface than Burr's separate hook families.

## 4. A generic emission design

**Proposed (Inference throughout this section).** One optional, host-supplied observer that run mode calls at fixed points, carrying GraphScene's own values and nothing else.

### 4.1 The protocol

```python
class RunObserver(Protocol):
    def observe(self, event: RunEvent) -> None: ...
```

- Passed as `observer: RunObserver | None = None` to `start_run`, `continue_run` and `execute_set`, beside `sink` and `call_sink`. `None` changes nothing, so every existing caller and test keeps passing.
- **Synchronous, on the loop thread**, as `LaunchSink` and `CallSink` are (`engine/run_loop.py:69-70`). The host keeps it fast or queues.
- **Not graph-declared.** Unlike hooks, it needs no name in `vocabulary.hooks`, so it observes every graph unchanged. Hooks stay what they are: graph-chosen side effects that may fail the run (`engine/run_loop.py:60-62`).
- **An exception out of `observe` propagates**, as a sink's does today. Swallowing it would be logging by stealth, and the library never logs (`.claude/context/graphscene.md:11`). A host that wants a trace failure never to stop a run wraps its observer.

### 4.2 The events

Every event is a `@dataclass(frozen=True)` with a `ClassVar` `kind`, as the model rule requires (`.claude/context/graphscene.md:71`).

| Event | Fields | Emitted where |
|---|---|---|
| `RunStarted` | `flow`, `mode` (`"start"` or `"continue"`), `entry`, `resume_outcome` | `start_run`/`continue_run`, after `_refuse_unprovided`, before the first walker call |
| `StepTaken` | `step: Action` (with its `passed`) | `_take`, for every step taken, before hooks |
| `PassCleared` | `members: tuple[str, ...]`, `round`, `number`, `pass_index` | `execute_set`, after `clear_set` returns `None` |
| `AttemptStarted` | `node`, `seq: int \| None`, `attempt`, `pass_index` | `_Runner.dispatch`/`call`, after the before-hook, immediately before `Executor.run`/`FunctionHost.run`, inside the member's task |
| `AttemptEnded` | `node`, `seq`, `attempt`, `result: NodeResult`, `settlement: Settlement` | `_run_pass`, beside the `Launch`/`CallRun` row |
| `AttemptAbandoned` | `node`, `seq`, `attempt`, `cause` (`"cancelled"` or `"sibling-raised"`) | `_run_pass`'s `except BaseException` branch, per launched task without a result |
| `Recorded` | `record: NodeRecord`, `step: Step` | `_drive`, after each `Walker.next` |
| `RunEnded` | `exit: RunExit \| None`, `raised: bool` | `start_run`/`continue_run`, in a `try … finally` around `_drive`, so a run that raises (`engine/run_loop.py:28-32`) still ends with `exit=None, raised=True` before the exception propagates |

The events wrap existing values (`Halt`, `Retry`, `Redispatch`, `model/run_control.py:120-159`) rather than restate them. `Recorded` clashes with the settlement class of that name; a real branch would pick `OutcomeRecorded`.

### 4.3 Identity and timing

- **No clock in GraphScene.** Events are emitted synchronously at the moment they describe, so the observer stamps them on receipt; the engine stays clockless but for the lock deadline (`adapters/state_file.py:84`). A host that queues events to another thread stamps before queueing.
- **No generated ids.** Run identity is the host's. Span identity is `seq` for a dispatch, `(pass_index, node, attempt)` for a call, within one run-mode call. `pass_index` is new: a per-set counter in `execute_set`.
- **Parent links are implied by order.** `AttemptStarted` follows its `PassCleared`, which follows its `StepTaken`, all on one thread (Documented for the loop thread: `engine/run_loop.py:58-59`, `:69-70`). Run → set pass nest, so an observer can keep them on a stack. Attempts do not: a pass runs up to `max_concurrent_dispatches` members at once (`engine/set_execution.py:13-15`, `:222`) and they end in finish order (`:237-238`), so attempt spans overlap and close out of order. The observer keeps open attempts in a map keyed by `seq` for a dispatch and `(pass_index, node, attempt)` for a call. GraphScene states the order rule; it never mints a parent id.

### 4.4 Executor correlation

**Documented:** a task created without a `context` argument "copies the current context and later runs its coroutine in the copied context" (https://docs.python.org/3/library/asyncio-task.html → `Task`; the same for `create_task`). Two routes follow; neither changes `Executor.run`'s signature.

- **Today, with no GraphScene code change.** `_run_pass` calls `counter.increment()` in the parent task immediately before `asyncio.create_task(runner.dispatch(...))` (`engine/set_execution.py:225-228`). A host `DispatchCounter` whose `increment` sets a `ContextVar` to the new total therefore has that `seq` copied into the member's task, and `Executor.run`, awaited inside the same task (`:176-179`, `:189-195`), can read it (Inference from the source and the docs). That replaces the flow host's node-and-result pairing (`host/node_sessions.py:34-41`) for dispatches. The attempt number is not covered: `book.attempt` is taken after `increment` (`:227`), but the host joins it from the `Launch` row carrying the same `seq`. Calls need no correlation: a call has no usage record (`model/run_control.py:104-105`).
- **With the observer.** `AttemptStarted` is emitted inside the member's task, after the before-hook and before `Executor.run`; a `ContextVar` set by `observe` there carries `(seq, attempt)` into the run (Inference from the same docs).

**The catch:** GraphScene does not state that `increment` runs in the parent task just before the task is created, nor that `Executor.run` runs in that task; its rule says only that a dispatch takes its `seq` "when it starts" (`engine/set_execution.py:15-17`). So the first route needs a documentation-and-test change in GraphScene, far cheaper than adding `seq` and `attempt` to what `Executor.run` receives, which #497 left open (`docs/scene-integration-layer-research/02-flow-host-module-map.md:179`).

### 4.5 Composition with the existing sinks

Keep `LaunchSink` and `CallSink` unchanged; `AttemptEnded` carries what both rows carry. Ship one helper, `fan_out(*observers)`, calling each in order and letting the first exception propagate — the composition Burr leaves to `with_hooks(...)` and LlamaIndex to its dispatcher hierarchy. The flow host passes `fan_out(sessions, trace_feed)`: `NodeSessions`, which already implements four protocols (`host/node_sessions.py:1-4`), stays as it is.

### 4.6 Durability, resume and where events go

An in-process observer loses whatever it holds when the process dies. Three cases need stating (Inference throughout, from the cited source).

- **A killed process** (a session killed mid-node, a remote job ending at its time limit) emits no `AttemptEnded` and no `RunEnded`; the `finally` of section 4.2 does not run on `SIGKILL`. The observer must therefore write through: one durable append per event, not a buffer flushed at the end.
- **A continued run** starts a new run-mode call: `continue_run` re-takes `current` (`engine/run_loop.py:183-184`), so `StepTaken` repeats for the re-taken step, attempt numbers restart at 1 (`:144`, `:180`), and the flow host resets its dispatch counter per drive in all five drivers (`host/loop_run.py:175`, `host/planning_run.py:216`, `host/setup_run.py:252`, `host/single_row.py:201`, `host/run_gates_run.py:412`), so `seq` restarts too. A consumer closes every still-open `AttemptStarted` as abandoned when it reads the next `RunStarted(mode="continue")`, and scopes `seq` and attempt identity to one run-mode call.
- **A continuing remote job** sees the event file only if it was committed and pushed with the run's other records. That is fork 05's to place.

**Where events go is not GraphScene's.** The observer is a sink the host implements. The same eight events can feed a local append-only file, an adopter's self-hosted collector (an OTLP endpoint, a self-hosted Langfuse or Phoenix), or a maintainer-hosted endpoint, by swapping the bridge's observer. Nothing in this design picks among those deployment shapes or closes any of them.

### 4.7 Step mode

Step mode needs nothing. The host calls `Walker.start`/`next`/`current` and receives every step (`engine/walker.py:55-93`); the `graphscene` CLI prints each step as one JSON line (`graphscene/README.md` → `## The command line`). A step-mode host derives its trace from what it already holds. The emission is run mode's alone, as hooks are (`model/hooks.py:10-11`).

### 4.8 Cost

| Part | Estimate (Inference) |
|---|---|
| `model/run_events.py`: eight events, the union, the protocol, `fan_out` | ~120 lines |
| `engine/run_loop.py` and `engine/set_execution.py`: the `observer` parameter threaded through `_drive`, `_Runner`, `_run_pass`; `pass_index`; eight emission points | ~50 lines changed |
| `__init__.py`, `facade/__init__.py`, `tests/test_public_surface.py` `_EXPECTED` | ~25 names; reviewed change by rule (`.claude/context/graphscene.md:62-63`) |
| Tests: `tests/model/test_run_events.py`; additions to `tests/engine/test_run_loop.py` (1 031 lines) and `test_set_execution.py` (840 lines) for order, abandoned attempts, retry passes, `None` observer unchanged | ~300–400 lines |
| `graphscene/README.md` section; `.claude/context/graphscene.md` rule for the observer | ~30 lines |
| Schema, walk-state document, step mode | none: no wire form changes |

No new dependency and no import-linter change: the model holds the types, the engine emits (`graphscene/pyproject.toml:52-60`). Comparable to the function node's run-mode wiring in scope (Inference, from `graphscene/README.md` → `## The function node`).

## 5. "GraphScene emits" against "the host derives"

| | Host derives (no GraphScene change) | GraphScene emits (section 4) |
|---|---|---|
| How | The bridge wraps `Executor`, `FunctionHost`, `DispatchCounter`, `LaunchSink`, `CallSink`; reads `RunExit` | One `observer=` argument |
| Attempt start time | From the executor wrapper | `AttemptStarted` |
| Set passes, retry passes, backoff | Not visible | `PassCleared` with `pass_index` |
| A set's passages | Lost unless a function node or the exit carries them | `StepTaken.step.passed` |
| Outcome → next step | Not visible without hooks | `Recorded` |
| Cancelled attempts | Inferred from a wrapper that saw a start and no row | `AttemptAbandoned` |
| Executor ↔ row correlation | Node-and-result pairing, as today; or a `ContextVar` set in `DispatchCounter.increment` (section 4.4) | A `ContextVar` set at `AttemptStarted` (section 4.4) |
| Reusable by another GraphScene host | No: each host rewrites the wrappers against unstated orderings | Yes: the events are generic; each host maps them to its own records (DevScene's mapping lives in its bridge) |
| Coupling risk | Wrappers lean on orderings GraphScene does not state: `increment` in the parent task right before `create_task` (`engine/set_execution.py:226-228`), `Executor.run` in that task | Every emission point is a stated, tested contract |
| Cost | Bridge code only; nothing in GraphScene | ~550 lines in GraphScene, mostly tests |

**Inference.** Deriving is enough for a first export of per-session spans with cost, since cost comes from the executor anyway. It is not enough for a trace showing a review round as the parent of its gates, retries and closing verdict — what makes a GraphScene trace worth more than a list of sessions. This agrees with the earlier grading of the callback as High / Adopt and "cheap", with tracing UIs outside GraphScene (`docs/scene-integration-layer-research/01-graphscene-comparison.md:107`, `:116`); the cost is mostly tests.

## 6. What the host adds and GraphScene must not

Events carry only graph strings and engine values — node ids, agent and function names, outcomes, failure classes, counters, round numbers, passages, the host's `seq` — none interpreted by the engine (`engine/transitions.py` → *"Routing reads declared primitives only"*). The host or bridge adds, and GraphScene never carries:

| Host-only datum | Where it lives today |
|---|---|
| Run id, branch, `stateDir`, the run kind (task, user review, docs) | the driver and its request |
| Session id, model, tokens, cache use, cost, wall-clock start, prompt text, stderr | `SessionUsage` (`host/claude_executor.py:86-106`) |
| What an agent name means (plan writer, reviewer), and its return document | `records/run_reports.py`; `host/node_sessions.py:49-54` |
| What an outcome means as a review verdict, a findings path in `GateRecord.detail` | the flow host's round handling (`model/walk_actions.py:20` calls the detail opaque) |
| What a `LedgerPassage.entry` names in the flow-progress ledger, and the ledger tick | the flow host reads the entry's meaning (`host/planning_entry.py:340`, `LedgerPassage(_P1) not in action.passed`; `host/printed_reads.py:245`; `commands/render.py:207`); the tick is a commit's `--flip` (`host/planning_functions.py:13-17`) |
| Commit SHAs, push results, gate verdicts, observations, the run summary | the function hosts and their records |
| The per-drive seq numbering for log files | `host/node_sessions.py:7-12` |

**Inference.** The line is the one GraphScene keeps for usage (`model/run_control.py:15-16`): GraphScene says which node ran, in what order, and how it settled; the host says what it meant and cost.

## Proposed answer

On #621's question 2, *what GraphScene would have to emit*:

1. **GraphScene gains one optional, generic run observer** (section 4): eight frozen events through `observer=`, synchronous, clockless and id-free, plus `fan_out`. *Reason:* a hookless host cannot recover set passes, a set's passages or the outcome-to-step decisions (section 2); hooks are graph-declared (`engine/run_loop.py:33-38`); the earlier research graded the callback Adopt (`docs/scene-integration-layer-research/01-graphscene-comparison.md:107`).
2. **Timing and run identity stay the host's.** *Reason:* synchronous emission makes receipt time event time, and the engine reads no clock today (section 4.3).
3. **Executor correlation goes through a context variable, not an API change** (section 4.4). The host can do it today from `DispatchCounter.increment`; GraphScene only has to state and test the ordering it rests on. *Reason:* task context copying is documented Python behaviour, and the alternative breaks the one protocol every adopter implements.
4. **TraceScene is fed by a host**, not by reading GraphScene's files: GraphScene writes only the walk state, a position (`model/walk_state.py:9`). This supports the maintainer's expectation (Inference).
5. **What changes in each party:**
   - `graphscene`: `model/run_events.py`, emission in `engine/run_loop.py` and `engine/set_execution.py`, public surface, README and context rule. No schema or wire change.
   - `devscene-flow-host`: passes `fan_out(...)` where it passes `sink=`/`call_sink=` today, at its five run-mode call sites (`host/loop_run.py:290`, `:304`; `host/setup_run.py:266`, `:280`; `host/single_row.py:204`, `:218`; `host/run_gates_run.py:429`, `:443`; `host/planning_run.py:296`, `:310`). Every engine row reaches GraphScene through one of these (`host/engine_run.py:28-32`), so wiring the five covers every phase. Its usage pairing moves to the context variable of item 3.
   - The bridge: owns the observer that turns events plus `SessionUsage` into trace records, joining DevScene meanings (section 6).
   - `tracescene`: receives generic span-like records from a host and never imports, depends on or reads anything of GraphScene's, as GraphScene never knows TraceScene (`_brief.md` → *The scenes never use one another*). The GraphScene-events → TraceScene mapping lives on the DevScene side, in the DevScene–TraceScene bridge's observer. Another host using both scenes writes its own mapping.
   - Scripts, CLI, plugin: no change.

## Follow-up branches

1. `chore_graphscene_launch_ordering_contract` — state in `engine/set_execution.py`'s rule, and pin with a test, that a dispatch's `DispatchCounter.increment` runs in the parent task immediately before its task is created and that `Executor.run` runs inside that task, so a host may carry the `seq` into its executor through a context variable. Waits on nothing. (Formerly `feat_graphscene_attempt_correlation`, an API change; section 4.4 shows a documentation-and-test change suffices.)
2. `refactor_flow_host_usage_pairing` — replace `NodeSessions`' node-and-result pairing with the `seq` its `DispatchCounter` sets in a context variable. Waits on 1.
3. `feat_graphscene_run_observer` — add the `RunObserver` protocol, its eight events (with `RunEnded` in a `finally`), `pass_index` and `fan_out` to GraphScene's run mode, with tests fixing the emission order. Waits on nothing; independent of 1 and 2.
4. The bridge's trace feed (named by fork 04) — an observer composed through `fan_out` beside `NodeSessions`, appending each event durably. Waits on 3 and on the bridge package existing; 2 makes its cost join exact.

## Dependencies on other forks

- **Fork 01** — assumes its inventory confirms that `NodeSessions` is the only consumer of `LaunchSink`/`CallSink` rows and that no record reads GraphScene's walk state as history.
- **Fork 03** — assumes the OpenTelemetry GenAI and Langfuse models accept spans whose timestamps and ids are assigned by the exporter after the fact. I did not verify that span start and end can be set explicitly (Unverified); if they cannot, the observer must run live, which this design already does.
- **Fork 04** — assumes the bridge, not `devscene-flow-host`, owns the trace observer, and holds the GraphScene-events → TraceScene mapping.
- **Fork 05** — assumes the bridge's event file is committed and pushed with the run's other records, at the same points, so a killed or time-limited remote job leaves it and a continuing job reads it (section 4.6).

## Open questions

1. Is a stated ordering contract (branch 1) acceptable as the long-term correlation, or does the maintainer want `seq` and attempt in `Executor.run`'s argument at the next breaking GraphScene release?
2. Should an observer's exception stop the run (proposed, matching sinks) or should GraphScene guard it? A real run that loses a trace export will show which hurts more.
3. Is `pass_index` enough for set-pass identity across a `continue_run`, or does a host need the set's position persisted? Only a real paused-and-resumed review round will show whether its trace reads correctly.
4. Should `StepTaken` carry the whole `Action` or a slimmer view? A real run's trace volume will tell.

## Fork verdict

GraphScene hands a host per-attempt rows, passages and a run exit, but no event stream: set passes, retries, a set's passages and the outcome-to-step decisions show only through graph-declared hooks, which the flow host does not use. A host can derive a coarse per-session trace with cost today, and exact executor-to-row correlation needs no API change: a context variable set in the host's dispatch counter reaches the executor, once GraphScene states and tests that ordering. A trace showing a walk's structure needs a small, clockless, generic run observer in run mode — about 170 lines of code and 300–400 of tests, no schema change — whose events the host appends durably so killed and continued runs still read correctly. Timing, run identity, where events go (local file, self-hosted or hosted collector) and every DevScene meaning stay with the host and the bridge. I am confident in the inventory, the gaps and the correlation route; the line estimates are inference.

## Review response

- SF1 — applied: all five run-mode call sites listed (Proposed answer 5), with `host/engine_run.py:28-32` for coverage.
- SF2 — applied: the pairing is described as a stated, indirect rule; section 5 names the unstated orderings.
- SF3 — applied: section 4.4 and the section 5 table add the `DispatchCounter.increment` route; branch 2 became `chore_graphscene_launch_ordering_contract`, a doc-and-test change that now comes first and no longer waits on the observer.
- SF4 — applied: context copying is Documented from the Python docs; "unverified" dropped from the verdict.
- SF5 — applied: new section 4.6 (durable append, orphan attempts closed at `RunStarted(mode="continue")`, `seq` reset at all five drivers); `RunEnded` moved into a `finally`; the fork 05 dependency rewritten.
- NtH1 — applied: stack for run → pass, map for overlapping attempts (4.3).
- NtH2 — applied: ledger row re-cited.
- NtH3 — applied: lead 5 cited at `:306`.
- NtH4 — applied: Burr's order claim tied to the concepts page.
- NtH5 — superseded by the framing amendment below: the mapping lives in the bridge.
- Hosting framing — applied: section 4.6 states the observer is sink-agnostic and leaves local, self-hosted and maintainer-hosted open.
- Framing amendment (the scenes never use one another) — applied: the `tracescene` optional extra and the separate adapter package are removed as homes; the GraphScene-events → TraceScene mapping lives in the DevScene–TraceScene bridge (Proposed answer 5, section 5 table, fork 04 dependency); no other passage has one scene import, depend on or read another.
