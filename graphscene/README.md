# graphscene

**Who reads this:** a contributor changing this package, and whoever later extracts it from this repository. It owns what GraphScene is, the boundary between it and the harness, and how its toolchain is run here.

## What it is

GraphScene is a generic flow-graph navigation library. Its `engine` layer holds the vocabulary check, the static checker and the walker, `Walker`, which walks a loaded graph and says what runs next without launching anything. A route may carry a `milestone`, and the next step's `passed` lists it as a `MilestonePassage`, so a host can tell that the walk reached a named point. A walk's state is kept through a `StateStore` the caller supplies, such as `FileStateStore`. It carries the generic flow-graph schema (format 7), those two checks, and loading: the facade composes the schema adapter, the builder, the vocabulary check and the static checker, in that order, before returning the parsed graph as typed objects. Its runtime dependencies are `jsonschema`, which the schema adapter validates with, and `referencing`, which keeps `return_violations` from retrieving a `$ref` outside the schema it is handed. A round node dispatches its gates as one set and joins them; a round that declares `writer` is a review loop — write, parallel gates, round, revision with the closed round's records, capped by its counter — and its rules are checked and walked only where a graph declares one. GraphScene declares how a node is run: an `asyncio` `Executor` protocol whose `run` takes a `Dispatch` and returns a `NodeResult`, either a `Completed` outcome or a `Failed` with an `infra`, `agent` or `undelivered` `FailureClass`. It ships a scriptable `StubExecutor` for tests and `return_violations` for checking an executor's return against a JSON Schema the executor names. The engine holds the execution rules: the per-set safety contract, the per-node retry and failure settlement, the undelivered breaker, and `execute_set`, which runs one dispatch set through the caller's `Executor`. The limits, `ExecutionLimits`, and the three host protocols, `RunSignals`, `DispatchCounter` and `LaunchSink`, come from the caller. `RunSignals.pause_requested` is handed the pending set, the members of the pass about to go out; whether that set is a stopping point is the host's. `ExecutionLimits.run_timeout_seconds` bounds a node's total run time and is no inactivity timeout: detecting a stalled session is the executor's, which returns it as an `infra` `Failed`. A walk runs in one of two modes. In step mode, `Walker`, synchronous, the host runs each action itself. In run mode, `start_run` and `continue_run`, `asyncio`, the engine runs each action through `execute_set`, records each result through the walker, and stops at an `End`, `Stop`, `Interrupt`, `Refused` or a `Halt`, returned as a `RunExit`. At most `ExecutionLimits.max_concurrent_dispatches` runs of a set are in flight at once, 10 by default.

**Hooks are run mode's, run through a `HookHost` the caller passes as `hooks`; a function node's `Call` runs through a `FunctionHost` the caller passes as `functions` (`## The function node`).** `Walker` runs neither.

- **Declaring them.** `vocabulary.hooks` declares every hook name a node's `before` or `after` may name; an absent `vocabulary.hooks` declares none, and a node naming an undeclared hook is refused at stage `vocabulary`. A dispatch node takes `before` and `after`, a function node `before` and `after`, a round node `before` and `after`, a terminal node `before` only. A dispatch node's `promptSource` names where the host reads its agent prompt from; GraphScene stores it as `prompt_source` and reads nothing in it.
- **The hosts.** `HookHost` has `provides(hook)` and an `async` `run(hook, call)`, where `call` is a `HookCall`: `BeforeDispatch`, `AfterDispatch`, `BeforeRound`, `AfterRound`, `BeforeCall` or `BeforeEnd`. `FunctionHost` has `provides(function)` and an `async` `run(call)` returning a `NodeResult`. Before any walker call, `start_run` and `continue_run` ask `provides` for every hook, then for every declared function, and raise `ValueError` with the store unread and unwritten. Hooks first: the graph's nodes in key order, within a node its `before` names then its `after` names; with `hooks` `None`, for the first name, `the graph names hook '<name>' and no hook host was given`; otherwise for the first name `provides` refuses, `the graph names hook '<name>', which the hook host does not provide`. Then each name in `vocabulary.functions`, in key order; with `functions` `None`, for the first name, `the graph names function '<name>' and no function host was given`; otherwise for the first name `provides` refuses, `the graph names function '<name>', which the function host does not provide`. A graph naming no hook runs whatever `hooks` is, and a graph declaring no function whatever `functions` is.
- **Where they fire.** Taking a step — the call's first step, the `current` step taken in place of a `Wait`, or the last record's step once no record was refused and the set had no halt — runs, before the loop acts on it: for each `RoundPassage` in its `passed`, in order, that round's after-hooks with `AfterRound(passage, step)`; then, for a `DispatchSet`, its round's before-hooks with `BeforeRound(dispatch_set)`, or, for an `End`, its terminal's before-hooks with `BeforeEnd(end)`. A `Wait` and a `Refused` are never taken. Each dispatch's before-hooks run with `BeforeDispatch(dispatch, seq, attempt)` after it takes its `Launch.seq` and attempt, before `Executor.run` and outside the `run_timeout_seconds` deadline; each call's before-hooks run the same way with `BeforeCall(call, attempt)`, before `FunctionHost.run`. After each record is recorded through `Walker.next`, unless the step returned is `Refused`, the recorded node's after-hooks run with `AfterDispatch(record, step)`, a function node's as a dispatch node's, before the next record is recorded. Each node's hooks run in declared order, awaited one at a time on the loop's thread.
- **Once per attempt.** A dispatch's before-hooks run once per attempt: a retried or redispatched node runs them again with its new `seq` and attempt. A call's run again with its new attempt.
- **Repeatable side effects.** A hook may run more than once for the same node, round or end — a retry, or a `current` that returns the same step again — so its side effects must be repeatable, as an executor's are.
- **An exception out of a hook propagates unchanged**, and what the walker saved stays saved. A dispatch whose before-hook raised runs no `Executor.run` and writes no `Launch` row, though it has taken its `seq`; the set's outstanding runs are cancelled and awaited first. A later `continue_run` takes `current` again, re-running that step's round after-hooks and before-hooks, and never re-runs a dispatch's after-hooks for a record already saved.

| Path | Holds |
|---|---|
| `src/graphscene/` | The typed package, `graphscene`. |
| `src/graphscene/__init__.py` | The public surface, re-exported from `graphscene.facade`. |
| `src/graphscene/schemas/flow-graph.schema.json` | The format-7 flow-graph schema, shipped as package data. |
| `src/graphscene/model/` | `errors.py`: `Violation`, `Stage` and `GraphError`, the one error shape every loading stage rejects a graph with. `flow_graph.py`: `FlowGraph` and the typed objects it holds: `NodeKind`, `Primitive`, `Verdict`, `BindingDeclaration`, `Edge`, `Node`, `OutcomeDeclaration`, `InterruptBinding`, `StopBinding`, `EndBinding`, `PredicateDeclaration`, `HookDeclaration`, `FunctionDeclaration`, `Vocabulary`, `CounterDeclaration`, `OnCapEdge`, `RouteEdge`, `BindingEdge`, `SkipEntry`, `DispatchNode`, `RoundNode`, `TerminalNode` and `FunctionNode`. `walk_actions.py`: the steps a walk returns and the passages it records: `Step`, `Action`, `Dispatch`, `DispatchSet`, `Wait`, `Interrupt`, `Stop`, `End`, `Call`, `Refused`, `GateRecord`, `Passage`, `SkipPassage`, `RoundPassage` and `MilestonePassage`. `walk_state.py`: `WalkState`, `OpenRound`, `RoundResume` and `Awaiting`, where a walk stands and the round a host resumes it in, with the loop `counters` a `RoundResume` seeds, and the `StateStore` and `PredicateHost` protocols. `execution.py`: the `Executor` protocol, how a node is run, the `FunctionHost` protocol, how a function node's `Call` is run, with the node contract every function keeps, and what their `run` returns: `NodeResult`, either `Completed` or `Failed`, with `FailureClass` naming why a run failed. `run_control.py`: the types and host protocols the execution rules compute over: `ExecutionLimits`, `HaltReason`, `Halt`, `NodeRecord`, `Recorded`, `Retry`, `Redispatch`, `Settlement`, `SetResult`, `Launch`, `CallRun` and `RunExit`, what a run of a walk ends with, and the `RunSignals`, `DispatchCounter`, `LaunchSink` and `CallSink` protocols; `RunSignals.pause_requested` is handed the pending set, and whether that set is a stopping point is the host's. `hooks.py`: the `HookHost` protocol, how a host runs the hooks a graph names in run mode, and the calls it runs them with: `HookCall`, one of `BeforeDispatch`, `AfterDispatch`, `BeforeRound`, `AfterRound`, `BeforeCall` and `BeforeEnd`. |
| `src/graphscene/engine/` | `vocabulary.py`: `vocabulary_violations`, the used-against-declared names check JSON Schema cannot express, reading the built `FlowGraph` and returning `Violation` values. `references.py`: `reference_violations`, that every node, counter, path, report-slot and prompt name the graph uses exists and `start` is listed in `entries`; not public. `static_check.py`: `static_violations`, the reference check, then the six graph checks (`reachable-from-start`, `reaches-terminal`, `fail-cycle-capped`, `gate-in-round`, `round-fan-out`, `atomic-one-predecessor`), each reason opening with its check id; `gate-in-round` and `round-fan-out` hold round rules, run on every round, and review-loop rules, run only on a review loop; `round-fan-out`'s let the writer reach the round directly or through function nodes that only the writer leads to. `review_loop.py`: whether a round is a review loop, and its writer's round number and its gates' convergence; not public. `transitions.py`: every move from one node to the next, including skips, binding edges and opening and closing a round; not public. `rounds.py`: recording a gate's outcome while its round's set is out, and the join once every gate is in, and entering a round with gates already recorded; not public. `walker.py`: `Walker`, whose `start`, `next` and `current` read the walk from its `StateStore`, step it and write it back; `start` takes an optional `RoundResume`, starting the walk at that round's number with the given gate outcomes recorded, the counters the resume carries seeded and every other counter at 0, the host deciding which round and which records. `safety.py`: `clear_set`, the per-set safety contract checked before anything of a dispatch set goes out — STOP, PAUSE, then the dispatch cap — returning a `Halt` or `None`. `breaker.py`: `UndeliveredBreaker`, the run-level breaker tripped by consecutive sets that had an `undelivered` result. `attempts.py`: `AttemptBook`, the per-node attempt rule turning a node's `NodeResult` into its `Settlement`. `set_execution.py`: `execute_set`, running one set of dispatches and calls through the caller's `Executor` and `FunctionHost` under those rules, at most `ExecutionLimits.max_concurrent_dispatches` runs in flight at once, writing a `Launch` row per dispatch and a `CallRun` row per call to the caller's `CallSink`, and returning a `SetResult`. `run_loop.py`: `start_run` and `continue_run`, the run loop driving a walk through the caller's `Executor` and `FunctionHost`, executing each set, or each `Call` as a set of one, through `execute_set` and recording its results through `Walker`, until it returns a `RunExit`, and running the hooks a graph names, `BeforeCall` among them, through the caller's `HookHost`. |
| `src/graphscene/adapters/` | `json_file.py`: `read_json_file`, reading a UTF-8 JSON file or raising a parse-stage `GraphError`. `schema.py`: `schema_violations`, validating against the shipped schema with `jsonschema` and the ECMA-262 pattern translator. `builder.py`: `build_flow_graph`, building the typed `FlowGraph` from a validated mapping. `walk_json.py`: `state_to_json` and `state_from_json`, a `WalkState`'s JSON form; `step_document`, a walk step's JSON form; `resume_from_json`, reading the round-resume document into a `RoundResume`; not public. `check_json.py`: `check_document`, a `GraphError`'s JSON form, the check document the command line prints; not public. `state_file.py`: `FileStateStore`, the `StateStore` keeping a walk's state in one JSON file. `return_schema.py`: `return_violations`, checking an executor's return against a JSON Schema it names. `stub_executor.py`: `StubExecutor`, the `Executor` that runs a node from a script for tests, and its script types `Scripted`, `ScriptedOutcome`, `ScriptedFailure` and `ScriptedStall`. |
| `src/graphscene/facade/` | `loading.py`: `load_graph` and `load_graph_file`, which validate a graph against the schema, build it, then run the vocabulary check and the static checker, and return a `FlowGraph` or raise `GraphError`. `cli.py`: `main`, the `graphscene` command line (`check`, `start`, `next`, `current`); not public. `__init__.py`: the composed surface the package root re-exports. |
| `tests/` | The `pytest` suite. Its tests mirror the layers, in `tests/model/`, `tests/engine/`, `tests/adapters/` and `tests/facade/`; package-wide tests (`test_boundary.py`, `test_layers.py`, `test_public_surface.py`, `test_flow_graph_schema.py`, `test_outside_citations.py`) stay at `tests/`. A new module lands with its own suite, `tests/<layer>/test_<module>.py`. |

## The function node

A function node is a step the host performs itself, by name, rather than a session it launches.

- **The declaration.** `vocabulary.functions` declares every function name a node may name; an absent `vocabulary.functions` declares none, and a node naming an undeclared function is refused at stage `vocabulary`. A node of `kind` `"function"` names its `function` and its `outcomes`, and may carry `args` (a map of strings handed to the host verbatim, templates unrendered), `heartbeat`, `skip`, `before`, `after` and `atomicWithPredecessor`. It is built as a `FunctionNode`, each name as a `FunctionDeclaration`.
- **The walk.** Arriving at a function node asks its `skip` entries as a dispatch node's are; when none holds, the walk returns a `Call` carrying `node`, `function`, `args`, `counters`, `closed_round` and `passed`, pending with `awaiting` `"call"`, and the host records its outcome through `Walker.next(outcome, node)`. A `Call` has no `agent`.
- **What a call spends.** `start_run` and `continue_run` run a `Call` as a set of one through `FunctionHost.run`. It takes its attempt from `AttemptBook` as a dispatch does, but no `Launch.seq`: it never calls `DispatchCounter.increment`, is never counted against `ExecutionLimits.dispatch_cap`, and writes no `Launch` row. A run that returned a result writes one `CallRun(node, function, attempt, max_attempts, result)` to the `CallSink` passed as `call_sink`, when one is given.
- **STOP and PAUSE.** STOP is always asked before a call goes out. PAUSE is asked too, except for a node flagged `atomicWithPredecessor`, whose call is exempt. A flagged node has exactly one predecessor, and it is not flagged (static check 13, `atomic-one-predecessor`), so PAUSE waits at most one node.
- **The closed round.** A call is transparent to the closed round: the `closed_round` it arrived with is passed on to the node its outcome routes to.
- **Re-running a failed call.** A function node may route an outcome to an interrupt binding resuming at itself. The `Interrupt` carries the call's `closed_round` and `passed`, and answering it with the binding's `resumeOutcome` re-arrives at the node, so the resumed `Call` carries the failed call's `closed_round` and `passed`. Every other resume, and a call's route and stop edges, carries none of the call's passages.
- **Failure classes.** A call's `Failed` is `infra` only when a retry is safe, retried as a dispatch's is; `agent` for the step's own reported failure; and never `undelivered`: a call returning one is a defect, and `execute_set` raises `ValueError("function '<function>' at node '<node>' returned an undelivered failure, which a call never returns")` with no row written.
- **The node contract.** Every function a `FunctionHost` runs keeps the eight-point contract stated once, in `src/graphscene/model/execution.py` → `FunctionHost`'s docstring: one effect, check before act, repeatable, its failure classes, cancellable, a wait bounded by slicing, inputs named not remembered, an exception a defect.
- **The walk-state document is version 4**, holding a `WalkState` with its pending action, a `call` among them, and each passage under its `kind`: `skip`, `round` or `milestone`; a document of another version is refused, never migrated (`src/graphscene/adapters/walk_json.py`). The step document of a `Call` is its encoding as `pending`.

## The layers

| Layer | Path | Holds | May import |
|---|---|---|---|
| `facade` | `src/graphscene/facade/` | Loading a graph, which composes the adapters and the engine, the composed surface the package root re-exports, and the `graphscene` command line, the one module that writes output. | `adapters`, `engine`, `model` and the standard library. |
| `engine` | `src/graphscene/engine/` | Checks and walks over the built model: the vocabulary check, the static checker, the walk with its rounds, the review-loop pattern, the execution rules and the run loop. | `model` and the standard library. |
| `adapters` | `src/graphscene/adapters/` | Reading a JSON file, validating against the schema with `jsonschema` and the ECMA-262 pattern translator, building the typed model, keeping a walk's state in a file, running a node from a script for tests, checking an executor's return against a JSON Schema. | `model`, `jsonschema`, `referencing` and the standard library. |
| `model` | `src/graphscene/model/` | The typed `FlowGraph` and its objects, `Violation`, `Stage` and `GraphError`, the walk state and its actions, the execution-rule types and limits, the hook calls, and the protocols the engine drives. | The standard library only. |

- **Imports point down only, and `engine` and `adapters` never import each other.** Only `facade` combines them.
- **Callers import from `graphscene` only and never name `graphscene.facade`.** No module inside the package imports from the package root; each imports the defining module of what it needs.
- **A `typing.Protocol` that an adapter implements and the engine drives is declared in `model`** — a state store, an executor, a host-answered predicate — so the adapter implements it without importing the engine. Nine exist: `StateStore`, implemented by `FileStateStore`; `PredicateHost`, implemented by the caller; `Executor`, implemented by `StubExecutor` and by a host; and `RunSignals`, `DispatchCounter`, `LaunchSink`, `HookHost`, `FunctionHost` and `CallSink`, each implemented by the caller.
- **New work goes by what it is.** A check or a walk over the model, and its rounds, goes in `engine`. A store, an executor or another format goes in `adapters`. A thin command-line entry point goes in `facade`. Walk state and checker findings, as plain types, go in `model`.
- **Every engine check reads the built `FlowGraph`, and loading runs schema → build → vocabulary → static.** A graph `load_graph` returns has passed all three checks, and a graph failing one stage never reaches the next.
- **The library never logs or prints.** It reports through return values and exceptions only. It has no user interface and keeps no state of its own: a walk's state is written only where the caller's `StateStore` puts it, and `FileStateStore` writes only the file it is given and its `<name>.lock` sibling. A command-line entry point in `facade` is the one place that may write output.
- **A walk refusal is a returned `Refused`, never an exception.** Loading raises `GraphError`; `FileStateStore` raises `ValueError` naming the file for a malformed state and `TimeoutError` naming the lock file when the lock is not acquired in time.

The direction and the confinement of `jsonschema` and `referencing` to `adapters` are `import-linter` contracts in `pyproject.toml` → `[tool.importlinter]`, ids `graphscene-layers` and `graphscene-jsonschema-in-adapters-only`, run by `tests/test_layers.py` with no cache. Run it alone:

```
bash scripts/python-service.sh --package graphscene test tests/test_layers.py
```

## The boundary

- **The harness side lives outside this directory, and the dependency points one way.** Harness-specific code — reading the harness's configuration, executing its agents, its planning hooks — goes in its own distribution outside `graphscene/`, named with a `devscene` prefix, and that distribution depends on `graphscene`. `graphscene` never depends on it, so extracting the library means moving this one directory.
- **The library imports only the standard library, itself and its declared runtime dependencies.** It names no `devscene`-prefixed module, never reads the harness's configuration file, and declares no `devscene`-prefixed dependency.
- **A new runtime dependency is a decision raised to the maintainer, never one an implementing run makes.** Adding a development tool to the `dev` dependency group is not restricted this way.

`tests/test_boundary.py` enforces the boundary, `tests/test_layers.py` the layer direction, and `tests/test_outside_citations.py` keeps docstrings and comments in the source and tests free of citations of documents outside the package, so all three rules travel with the library when it is extracted.

## The command line

`graphscene` is for a host not written in Python, or a shell script: it loads a graph and walks it one step at a time over a state file the caller names. It reads no configuration.

| Command | Arguments |
|---|---|
| `check` | `<graph>` |
| `start` | `<graph> <state> [--entry <node>] [--resume <file>] [--answer <predicate>=true\|false …]` |
| `next` | `<graph> <state> --outcome <outcome> [--node <node>] [--detail <text>] [--answer <predicate>=true\|false …]` |
| `current` | `<graph> <state>` |

`--resume` names a round-resume document, `{"round", "number", "records"}`, each record the walk-state document's `{"gate", "outcome", "detail"}`.

Every command loads the graph first and prints one JSON document on stdout as one ASCII-only line. Both documents are encoded in `adapters`, never by the command module:

- **The check document** (`adapters/check_json.py`), printed by `check` and by any command whose graph is rejected: `{"stage", "violations": [{"path", "check", "reason"}]}`. A graph that loaded is `{"stage": null, "violations": []}`. `path` is the dotted path, `""` for the root. `check` is set only for stage `static`, from the check id the reason opens with, and `reason` is then the text after it; otherwise `check` is `null` and `reason` is verbatim.
- **The step document** (`adapters/walk_json.py`), printed by `start`, `next` and `current`: the action as the walk-state document encodes `pending`, or `{"kind": "refused", "reason"}`. A dispatch's `prompt_variant` is the prompt variant last routed to the node (`WalkState.prompts`), or `null`; it is never the text of an agent prompt.

**Predicate answers come only through repeated `--answer <predicate>=true|false`**, one per predicate. A predicate left unanswered is refused by the walk, never guessed.

| Exit | Meaning |
|---|---|
| `0` | The graph loaded (`check`), or the walk returned an action. |
| `1` | The graph was rejected; stdout holds the check document. |
| `2` | Usage; the usage text is on stderr. |
| `3` | The walk refused; stdout holds the step document with `"kind": "refused"`. |
| `4` | An input could not be read or used — an unreadable file, a malformed state or resume file, a state lock not acquired: one `graphscene: <message>` line on stderr and nothing on stdout. |

`--help`, on `graphscene` or on any command, is the one exception to the one-JSON-document rule: it prints the help text on stdout and exits `0`.

Install the console script into the package environment first, outside any sandbox (this provisions every package's environment):

```
bash scripts/python-service.sh provision
```

Then run the command from the repository root:

```
uv run --frozen --no-sync --project graphscene graphscene check graphscene/tests/fixtures/flow_graph/valid_generic.json
```

A walk over the same graph, its state in `walk.json`. `start` prints the `draft` dispatch:

```
uv run --frozen --no-sync --project graphscene graphscene start graphscene/tests/fixtures/flow_graph/valid_generic.json walk.json
```

Recording `draft`'s outcome enters `review_round`, whose gate `edit_check` asks the predicate `stage_disabled`; without its answer the walk refuses, exit `3`. With it, `next` prints the round's dispatch set:

```
uv run --frozen --no-sync --project graphscene graphscene next graphscene/tests/fixtures/flow_graph/valid_generic.json walk.json --outcome done --answer stage_disabled=false
```

`bash scripts/python-service.sh run` is not a route to the command: its `graphscene` row names no console script, and its exit mapping would collapse `1`–`4` into `1`.

## Running the toolchain

Every command goes through `scripts/python-service.sh`, run from the repository root.

Lint:

```
bash scripts/python-service.sh --package graphscene lint
```

Typecheck:

```
bash scripts/python-service.sh --package graphscene typecheck
```

Test:

```
bash scripts/python-service.sh --package graphscene test
```

`test` forwards paths to `pytest`, relative to `graphscene/`:

```
bash scripts/python-service.sh --package graphscene test tests/test_boundary.py
```

`typecheck` takes no argument (one is refused, exit 2): it runs `mypy` over the whole package, `src` and `tests`.

Provision every package's environment, outside any sandbox:

```
bash scripts/python-service.sh provision
```

## Gating

The package is gated by gate 13's legs 13e–13g ([`docs/development.md`](../docs/development.md) → `## 5. Verifying a change`).
