# Scene integration layer research — GraphScene against comparable flow-graph libraries

**Who reads this:** the maintainer deciding what GraphScene must gain before extraction and adopter integration (#425), and fork 05, which weighs where GraphScene sits on the free / paid line. **It owns:** what GraphScene can and cannot do next to LangGraph, `pydantic-graph`, LlamaIndex Workflows, Apache Burr, CrewAI Flows, Temporal and Microsoft Agent Framework's declarative workflows; each gap sorted into adopt / build later / out of scope; a re-check of `docs/second-runtime-port-decision.md`; whether GraphScene has a standalone audience. **It does not own:** which `devscene-flow-host` module is generic (fork 02), licensing (fork 04), or the free / paid line (fork 05).

## How this was researched

- **Date.** All web sources were retrieved on 2026-11-29.
- **Route.** GraphScene was read at `e19d7fef` (`graphscene/README.md`, `pyproject.toml`, `src/graphscene/`), lines counted with `wc -l`. The other libraries (Microsoft Agent Framework added after review) were checked against official docs, `gh api repos/<owner>/<repo>` for licence and stars, and PyPI's JSON API for versions. Web searches looked for declarative LangGraph formats and LlamaIndex nesting.
- **The three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`. **Documented**: a source states it; the URL or `path:line` is given. **Inference**: this fork's own conclusion, labelled. **Unverified**: no primary source checked states it, or the only source is secondary.
- **Limits.** Pages were read through a summarising fetch tool; a point a page did not cover is cited elsewhere or marked Unverified. No library was installed or run.

## 1. What GraphScene is, measured

| Measure | Value | Source |
|---|---|---|
| Source, Python | 4,881 lines | `wc -l` over `graphscene/src/**/*.py` |
| Source, shipped schema | 495 lines | `graphscene/src/graphscene/schemas/flow-graph.schema.json` |
| Tests, Python | 9,142 lines, 34 `test_*.py` files, 422 test functions | `wc -l` and `grep -c "def test_"` over `graphscene/tests/` |
| Test fixtures, JSON | 2,160 lines | `graphscene/tests/**/*.json` |
| Version | 0.1.0, unpublished | `graphscene/pyproject.toml` |
| Runtime dependencies | `jsonschema`, `referencing` | `graphscene/pyproject.toml` |
| Python floor | 3.11 | `graphscene/pyproject.toml` |
| Callers in this repository | `devscene-flow-host` only (21 modules import it: 18 under `host/`, 3 under `commands/`) | `grep -rlE "^\s*(from\|import) graphscene" devscene-flow-host/src` |
| Graphs in this repository | one, `task_plan_writing` (8 nodes: 6 dispatch, 1 round, 1 terminal, format 5) | `scripts/flows/task_plan_writing.graph.json` |

The issue's "~4,900 src / 9,100 tests" holds (Documented, counts above).

**What it is, in one paragraph.** GraphScene is a *control-flow walker*, not a state-carrying graph. A graph is a JSON document validated against a shipped schema, built into typed objects, then checked for vocabulary and five static properties (`graphscene/README.md` → `## What it is`). A walk's state is "a position, never a history": pending node, counters, round numbers, gate records (`graphscene/src/graphscene/model/walk_state.py:9`, `:54-65`). Nodes return a string outcome and an opaque `detail` string (`graphscene/src/graphscene/model/execution.py:55-59`); no data travels between nodes through GraphScene. Running a node is an `Executor` the caller supplies (`execution.py:71-74`). The engine owns retries, failure classes, an undelivered breaker, a per-set safety check (STOP, PAUSE, dispatch cap) and bounded concurrency, default 10 (`graphscene/src/graphscene/model/run_control.py:38-43`). It runs in step mode (`Walker`, the host acts on each step) or run mode (`start_run` / `continue_run`); a CLI exposes step mode as JSON for non-Python hosts (`graphscene/README.md` → `## The command line`).

## 2. The other libraries, checked

| Library | Version (PyPI) | Licence | GitHub stars | Shape |
|---|---|---|---|---|
| LangGraph | 1.2.24, released 2026-11-20 | MIT | 45,556 | Graph of functions over a typed shared state |
| `pydantic-graph` | 2.77.0 | MIT | 21,439 (the `pydantic-ai` monorepo) | Typed nodes; a newer builder API with parallel steps |
| LlamaIndex Workflows (`llama-index-workflows`) | 2.26.1 | MIT | 472 (`run-llama/llama-agents`, which `run-llama/workflows-py` now resolves to) | Event-driven steps |
| Apache Burr (`apache-burr`; the old `burr` name says "This package has moved to apache-burr") | 0.43.0, uploaded 2026-08-25 | Apache-2.0 | 2,611 | State machine of actions, with a tracking UI |
| CrewAI (Flows) | 1.15.45 | MIT (repository) | 61,350 | Decorated methods on a `Flow` class |
| Temporal (`temporalio` Python SDK; server) | 1.37.0 | MIT (SDK and server) | 1,259 (SDK); 24,734 (server) | Durable execution of workflow code over an event history |
| Microsoft Agent Framework, declarative workflows (`agent-framework-declarative`) | 1.5.1 | MIT (PyPI classifier) | not read (`gh api repos/microsoft/agent-framework` returned 404) | Workflows loaded from YAML |

Sources (Documented): `https://pypi.org/pypi/<package>/json`; `gh api repos/<repo>` for each repository named. Stars measure visibility, not adoption.

- **LangGraph.** State is "a typed schema" whose keys can carry reducers through `Annotated`; a conditional edge can return `Send` objects for map-reduce where the count is known only at runtime; nodes are "sync or async functions" and may return `Command(update=…, goto=…)`; subgraphs checkpoint under the parent thread's namespace; `.compile()` checks for orphaned nodes. (Documented: `https://docs.langchain.com/oss/python/langgraph/graph-api`.) Checkpointers `InMemorySaver`, `SqliteSaver`, `PostgresSaver`, keyed by `thread_id` (Documented: `https://docs.langchain.com/oss/python/langgraph/persistence`), the last two as separate MIT packages, `langgraph-checkpoint-sqlite` 3.1.3 and `langgraph-checkpoint-postgres` 3.2.1 (Documented: PyPI JSON). `get_state_history`, replay from a `checkpoint_id`, and `update_state`, which "creates a new checkpoint that branches from the specified point" (Documented: `https://docs.langchain.com/oss/python/langgraph/use-time-travel`). `interrupt()` / `Command(resume=…)` need a checkpointer; on resume "the node runs again from its beginning" (Documented: `https://docs.langchain.com/oss/python/langgraph/interrupts`). Seven stream modes, with subgraph streaming (Documented: `https://docs.langchain.com/oss/python/langgraph/streaming`). `add_node(..., retry_policy=RetryPolicy(...))` retries a node, `max_attempts` 3 "including the first"; a node `timeout` raises `NodeTimeoutError`, "retryable by default"; `set_node_defaults` sets graph-wide defaults (Documented: `https://docs.langchain.com/oss/python/langgraph/fault-tolerance`). A Functional API (`@entrypoint`, `@task`) uses "ordinary language control flow" (Documented: `https://docs.langchain.com/oss/python/langgraph/functional-api`). Studio, "a specialized agent IDE" with time travel (Documented: `https://docs.langchain.com/langsmith/studio`), is served from smith.langchain.com against a local `langgraph dev` server, whose documented route needs "An API key for LangSmith" (free) (Documented: `https://docs.langchain.com/oss/python/langgraph/local-server`). Whether Studio works with no key is Unverified.
- **`pydantic-graph`.** Nodes are `BaseNode` subclasses whose `run` return annotation defines the edges; state and deps arrive through `GraphRunContext`; `graph.iter()` steps; `graph.render()` produces Mermaid; it "can be used on its own, with or without GenAI" (Documented: `https://pydantic.dev/docs/ai/graph/graph/`). The builder API adds `@g.step` functions, `.map()` fan-out and `g.join(reducer, …)`; "reduce order is completion order" (Documented: `https://pydantic.dev/docs/ai/graph/beta/`, `https://pydantic.dev/docs/ai/graph/beta/parallel/`). **Persistence is not supported in the graph library**: "Neither the graph builder API nor the original Graph API snapshots graph state", and `pydantic_graph.persistence` "was removed in V2". For save, resume and fork the page points up a layer, to the pydantic-ai Harness's `StepPersistence` capability, and to a durable execution engine for crash survival (Documented: `https://pydantic.dev/docs/ai/graph/beta/`). So persistence moved to pydantic-ai rather than vanishing. That the file and in-memory persistence many remember belonged to V1 is Inference from "removed in V2".
- **LlamaIndex Workflows.** `@step` functions take and return typed Pydantic events; `ctx.store` holds per-run state; a step returning `list[Event]` fans out, `ctx.collect_events` fans in; `handler.stream_events()` streams; `workflow.validate()` checks that produced events have consumers; installable standalone as `llama-index-workflows` (Documented: `https://developers.llamaindex.ai/python/llamaagents/workflows/`). Human input is an `InputRequiredEvent` / `HumanResponseEvent` pair; a paused run's context is saved with `ctx.to_dict()` (Documented: `https://developers.llamaindex.ai/python/llamaagents/workflows/human_in_the_loop/`). `llama-index-utils-workflow` draws every possible path or the latest run, as HTML or Mermaid (`draw_all_possible_flows`, `draw_all_possible_flows_mermaid`, `draw_most_recent_execution`, and its Mermaid form) (Documented: `https://developers.llamaindex.ai/python/llamaagents/workflows/drawing/`). Nesting: the old `add_workflows` slot API was deprecated and removed from `workflows-py`; a sub-workflow is now run from inside a step (Documented: `https://github.com/run-llama/llama_index/issues/19839`, an issue thread, and the v0.12.15 docs page `https://docs.llamaindex.ai/en/v0.12.15/understanding/workflows/nested/` for the old API; current API not read, so the shape is Unverified).
- **Apache Burr.** Actions are decorated functions declaring the state keys they read and write; a tracking UI shows every step; it is "undergoing incubation" at the ASF (Documented: `https://burr.apache.org/`). `MapStates`, `MapActions` and `TaskBasedParallelAction` fan out and `reduce` merges; parallel branches run as sub-applications and appear in the UI as child applications (Documented: `https://burr.apache.org/concepts/parallelism/`). Persisters implement `BaseStatePersister`, write after each action, resume with `initialize_from`, and fork from a prior `sequence_id` (Documented: `https://burr.apache.org/concepts/state-persistence/`). Shipped persisters: SQLite, PostgreSQL (psycopg2), Redis, MongoDB and Aerospike, plus async SQLite, Postgres and Redis (Documented: `https://burr.apache.org/reference/persister/`).
- **CrewAI Flows.** `@start`, `@listen`, `@router`; `self.state` dict or Pydantic model; `@persist`, defaulting to `SQLiteFlowPersistence`, with resume by `id` and fork by `restore_from_state_id`; `@human_feedback` (1.8.0+); `flow.plot()` writes interactive HTML; `stream = True`; `flow.usage_metrics` aggregates token usage (Documented: `https://docs.crewai.com/en/concepts/flows`). CrewAI describes itself as "a standalone Python framework with its own primitives" (Documented: `https://github.com/crewAIInc/crewAI`).
- **Temporal.** Workflows are ordinary code, re-run from an ordered event history on recovery, so they must be deterministic; activities do the I/O and "aren't executed again during replay" (Documented: `https://docs.temporal.io/workflows`). Signals, Queries and Updates message a running workflow (Documented: `https://docs.temporal.io/encyclopedia/workflow-message-passing`). Child workflows exist, each with its own event history (Documented: `https://docs.temporal.io/child-workflows`). "A Reset terminates a Workflow Execution and creates a new Workflow Execution with the same Workflow Type and Workflow ID", copying history up to a reset point, which must be a `WorkflowTask*` event (Documented: `https://docs.temporal.io/workflow-execution/event`). It needs a server (`temporal server start-dev` locally) and has a Web UI (Documented: `https://github.com/temporalio/temporal`). SDKs exist in Go, Java, TypeScript and Python, among others (Documented: `https://docs.temporal.io/workflows`).
- **Microsoft Agent Framework, declarative workflows.** `pip install agent-framework-declarative`; `WorkflowFactory().create_workflow_from_yaml_path(...)` converts YAML "into executable workflow graphs". Python actions include `If`, `Foreach`, `GotoAction`, `InvokeAzureAgent`, `InvokeFunctionTool`, `InvokeMcpTool` (with `requireApproval`), `Question` and `RequestExternalInput` (Documented: `https://learn.microsoft.com/en-us/agent-framework/workflows/declarative`). The page documents no JSON Schema check of the workflow file and no static check for cycles or reachability; its only cycle rule is about state values, not the graph (Inference from the page read; absence is not proof). A 1.0 announcement is on Microsoft's dev blog (secondary, not fetched). This is the closest competitor to GraphScene's "flow as a file" idea, and the original draft missed it.

## 3. Capability matrix

Cells come from section 2's sources and, for GraphScene, section 4's paths. `—` means not checked.

| Capability | GraphScene | LangGraph | pydantic-graph | LlamaIndex WF | Burr | CrewAI Flows | Temporal | MS AF declarative |
|---|---|---|---|---|---|---|---|---|
| Shared typed state (reducers) | No (position only) | Yes (yes) | Yes (joins) | Yes (no) | Yes (`reduce`) | Yes | Yes (code) | Variables |
| Dynamic fan-out | No (gates fixed in the graph) | Yes (`Send`) | Yes (`.map()`) | Yes | Yes | Partial (parallel listeners) | Yes (code) | `Foreach` (parallelism —) |
| Subgraphs / composition | No | Yes | — | Partial (workflow run inside a step) | Yes | — | Yes (child workflows) | — |
| Checkpoint every step | Yes, latest only | Yes | No (moved to pydantic-ai) | Context save | Yes | Yes (`@persist`) | Yes (event history) | — |
| History / time travel / fork | No | Yes | No | No | Fork | Fork | Replay; reset to a workflow-task event | — |
| SQLite / Postgres stores shipped | No (one JSON file, `fcntl`) | Yes | No | No | Yes (SQLite, Postgres, Redis, MongoDB, Aerospike) | SQLite | Server's own | — |
| Streaming / events | Partial (`LaunchSink`, hooks) | Yes | No | Yes | Yes (UI) | Yes | Partial (Queries, pull) | — |
| Human-in-the-loop primitive | Yes (`interrupt` binding + resume outcome) | Yes | Via `iter()` | Yes | Yes | Yes | Yes (Signals / Updates) | Yes (`Question`, `RequestExternalInput`) |
| Plain-function nodes | No (an `Executor` per graph) | Yes | Yes | Yes | Yes | Yes | Yes | `InvokeFunctionTool` |
| Visual debugger / tracing UI | No | Yes (Studio) | Mermaid only | Yes (HTML and Mermaid) | Yes | `plot()` | Yes (Web UI) | — |
| Declarative graph file | Yes (JSON) | No (third-party YAML loaders) | No | No | No | No | No | Yes (YAML) |
| Schema check of the graph file | Yes (shipped JSON Schema) | — | n/a | n/a | n/a | n/a | n/a | Not documented |
| Static checker beyond orphans | Yes (5 checks) | Orphans at `compile()` | — | Consumer check | — | — | No | Not documented |
| Review rounds built in | Yes | No | No | No | No | No | No | No (loops by `GotoAction`) |
| Schema-checked agent returns | Yes (JSON Schema) | Pydantic state validation | Types | Pydantic events | — | Pydantic state | No | — |
| Per-node retry | Yes | Yes (`RetryPolicy`) | No | — | — | — | Yes (activities) | — |
| Failure classes, undelivered breaker, STOP / PAUSE / cap per set | Yes | No | No | — | — | — | Partial (activity failures) | — |
| Non-Python hosts | CLI step mode | JS port | No | No | No | No | Many SDKs | .NET (C# reference on the same page) |

On "declarative graph file": the one search found only third-party YAML loaders for LangGraph (`langgraph-declarative`, `yamlgraph`, `yagra`, all on PyPI, secondary to LangGraph itself). Of the libraries compared, only Microsoft Agent Framework ships one, in YAML, without a documented schema check or static checker (section 2). Outside agent frameworks the idea is old: AWS Step Functions defines state machines in JSON (Amazon States Language) and the CNCF Serverless Workflow spec does the same in YAML or JSON (Unverified: not fetched for this fork). So "a graph as a file" is not distinctive; a schema-validated, statically checked file with a review-round primitive is (Inference).

## 4. GraphScene's side, both directions

### Where it is behind

- **No data state.** Outcomes are strings and `GateRecord.detail` is "the host's opaque detail, such as a findings path" (`execution.py:55-59`, `graphscene/src/graphscene/model/walk_actions.py:20`). In DevScene the data lives in committed files the agents read (Inference, from `docs/second-runtime-port-decision.md:46`).
- **Fixed fan-out, no composition.** A round's `gates` are a tuple fixed in the graph (`graphscene/src/graphscene/model/flow_graph.py:126-138`); the schema has no subgraph or include construct.
- **Latest state only, POSIX only.** One walk per file, locked with `fcntl.flock`; "Platforms without `fcntl`" are not covered (`graphscene/src/graphscene/adapters/state_file.py:9`, `:15`, `:20`; `docs/paid-team-layer-research.md:157`).
- **No event stream beyond run-mode hooks and `LaunchSink`**; the 2026-11-24 document's item 5 asks for a callback over every passage (`docs/paid-team-layer-research.md:306`). **No diagram renderer** ("Rendering" is a #425 milestone).
- **Nodes are not functions.** An adopter writes one `Executor` and switches on `dispatch.agent`. For plain Python steps this is more ceremony than any compared library asks for (Inference).

### Where it is ahead

- **A graph is a schema-validated, statically checked file.** JSON, validated against a shipped schema, loaded as schema → build → vocabulary → static (`graphscene/README.md` → `## The layers`). A graph file alone is not unique: Microsoft Agent Framework loads workflows from YAML (section 2). The shipped schema and the static checker are what its page does not document (section 3).
- **A deeper static check.** `reachable-from-start`, `reaches-terminal`, `fail-cycle-capped`, `gate-in-round`, `round-fan-out` (`graphscene/README.md` → the `src/graphscene/engine/` row). `fail-cycle-capped` refuses an uncapped retry loop before a run; LangGraph meets the same risk at run time with a recursion limit of 10,007 super-steps (Documented: graph-api page).
- **Review rounds as a primitive.** A round declaring `writer` is write → parallel gates → join → revision with the closed round's records, capped by a counter (`graphscene/README.md` → `## What it is`). In the others this is assembled from a loop, a fan-out, a reducer and a counter in state (Inference).
- **An execution contract for agents.** Failure classes `infra` / `agent` / `undelivered`, per-node retry settlement, the undelivered breaker, STOP / PAUSE / dispatch cap checked before each set (`graphscene/README.md` → `## What it is`; `execution.py:14-23`). LangGraph has per-node `RetryPolicy` and timeouts (section 2), so per-node retry is not distinctive. What no compared library was found to document is the rest: an `undelivered` class that does not count as one of the node's attempts, the run-level breaker over it, and STOP / PAUSE / dispatch cap checked before each set (Inference from the pages read).
- **Return checking that never fetches** a remote `$ref` (`graphscene/src/graphscene/adapters/return_schema.py:1-20`); typed returns elsewhere are Pydantic validation, so this is a small edge.
- **Step mode over a CLI.** `graphscene start|next|current` prints one JSON line and exits `0`–`4` (`graphscene/README.md` → `## The command line`). Temporal's native SDKs are stronger and much heavier (Inference).
- **Provider neutrality is not a differentiator.** LangGraph, pydantic-graph, LlamaIndex Workflows, Burr and Temporal are all provider-neutral at the graph layer: a node is any function (Inference, from the API pages cited in section 2). GraphScene's neutrality is real (`graphscene/README.md` → `## The boundary`; no Claude executor, per #425) but shared (Inference).
- **Runs agents that are CLI sessions.** Because a node is an executor, not an API call, a node can be a Claude Code headless session billed under a subscription. (`docs/second-runtime-port-decision.md:48-50`). Any compared library can run a subprocess from a node, so this is a fit, not exclusive (Inference).

## 5. The gaps, sorted

Weight is what a non-DevScene adopter would miss: how often the capability leads the compared docs, and how hard it is to work around (Inference; no adopter survey exists).

| Gap | Weight | Sort | Why |
|---|---|---|---|
| A `SqliteStateStore`: many walks keyed by id, step history, a transaction as the lock | High | **Adopt** (before extraction) | LangGraph, Burr and CrewAI ship SQLite; LangGraph and Burr ship Postgres (section 2). It also fixes Windows. `sqlite3` is in the standard library, so no new dependency. #425's store lead already shapes it. |
| An event callback over every step and passage | High | **Adopt** | Needed for tracing (TraceScene) and live output; #425 met the symptom. Cheap: `Passage` values already exist. |
| A Windows-compatible lock in `FileStateStore` | Medium | **Adopt** | Subsumed if the SQLite store becomes the default; otherwise a `msvcrt` branch. |
| A diagram from a graph (Mermaid) | Medium | **Adopt** | `pydantic-graph`, LlamaIndex and CrewAI ship it in one call, drawn from code annotations, so it is table stakes rather than a differentiator; from a JSON graph it is cheap. Already the #425 "Rendering" milestone; Studio needs it. |
| A function-node convenience executor (map `agent` → `async` callable) | Medium | **Adopt** | A few dozen lines; removes the largest first-hour friction for a non-agent adopter. Not a provider executor, so it does not cross the 2026-11-25 "no provider executor" decision. A Python builder, #425's "Authoring" milestone, is the matching first-hour path for graph authoring, as in `pydantic-graph` and LangGraph. |
| Step history with replay / fork from a past step | Medium | **Build later** | Falls out of the SQLite history; fork needs design against rounds and counters. |
| Subgraphs / graph includes | Medium | **Build later** | Decide from the unit-loop, review, QA and Run-gates graphs #425 brings. |
| Dynamic fan-out (a round over a runtime list) | Medium | **Build later** | The unit loop's plan items are the first in-house case; a round over a host-answered list fits the model. |
| A Postgres store as an optional extra | Low now | **Build later** | Server-style hosts only; the protocol already allows it. |
| Shared typed data state with reducers | High for general adopters | **Out of scope** | The core of LangGraph and Burr; it would make a different library, and position-only state keeps DevScene's ledger the one source of truth (section 6). Say so in the README. |
| A visual debugger / tracing UI | High for general adopters | **Out of scope** for GraphScene | Belongs to Studio or a TraceScene reading the event callback. |
| Token streaming | Low | **Out of scope** | Inside the executor; GraphScene never sees model output. |

## 6. `docs/second-runtime-port-decision.md`, re-checked

| Claim | Still holds? |
|---|---|
| The planning loop maps onto LangGraph primitives (`:13-27`) | **Holds, and is now proven a second way**: the same loop runs on GraphScene (`scripts/flows/task_plan_writing.graph.json`). The mapping still matches the current LangGraph docs. |
| A checkpointer would be a second source of truth (`:44-46`) | **Holds for DevScene, and GraphScene was designed around it**: its state is a position, not a history (`walk_state.py:9`), and DevScene resumes from its ledger and round files (#425, citing #464). It does **not** hold for an adopter without such files. For them the store *is* the only record, which is why section 5 puts the SQLite store first. |
| The port moves billing onto the API (`:48-71`) | **Holds as an argument against LangGraph-native agents**, not against LangGraph as a walker. A LangGraph node can run a CLI session as easily as GraphScene's executor does (Inference). So the billing argument justifies "agents are CLI sessions", not "GraphScene instead of LangGraph". |
| A graph runtime cannot do what the orchestrator's judgment does (`:72-77`) | **Partly superseded.** #424 / #495 moved script-driven planning onto GraphScene and #425 makes the graph driver the headless default, so "routing by code" has been taken, with GraphScene. The point still applies to terminal-started flows, which keep an orchestrator session (#425). |

What the document does not answer, and this fork can only partly: **why GraphScene rather than LangGraph as the walker.** For: section 4's advantages. Against: LangGraph's checkpointers, history, `Send`, subgraphs, Studio and community. No document here records that choice (searched `docs/second-runtime-port-decision.md` and #425). Inference: defensible for DevScene; write it down before extraction, as it is an adopter's first question.

## 7. Does GraphScene have a standalone audience?

- **Evidence for none today.** 0.1.0, unpublished; one caller; one graph; no data state, history or Windows support (sections 1, 4). Section 5's "High" rows are all missing or out of scope.
- **The niche that could exist.** Teams running agents as headless CLI sessions who want the flow as a checked file with capped write-review-revise loops: DevScene's own case. No search for such adopters was made and no evidence of demand was found.
- **The competition for that niche.** The first competitor for "agents run from a reviewable workflow file" is Microsoft Agent Framework's declarative workflows: YAML, agent and tool invocation, loops and human-input actions, from a large vendor (section 2). After it, LangGraph plus a subprocess node plus a third-party YAML loader, with a far larger community (section 3). Declarative workflow files are also long established outside agent frameworks (Step Functions, Serverless Workflow; Unverified, not fetched). GraphScene's edge is the shipped schema, the static checks, the round primitive and the undelivered/breaker contract, which are real but narrow.
- **As a showcase.** Layered under `import-linter` (`graphscene/README.md` → `## The layers`), boundary-tested (`graphscene/tests/test_boundary.py`), `mypy` strict (`graphscene/pyproject.toml`), about 1.9 test lines per source line. It reads well as engineering (Inference).

**Finding (Inference):** GraphScene has no credible general-purpose audience now, and section 5's out-of-scope rows mean it will not compete with LangGraph or Burr for general workflow users even after the adopt rows land. It is DevScene's engine, with an unproven niche in CLI-session agent review pipelines. The adopt rows pay off for DevScene itself (Windows, tracing, Studio rendering) either way.

## Open questions

- Whether LangGraph Studio works with no LangSmith key; the documented local route needs a free one.
- Whether Microsoft Agent Framework validates a declarative workflow against a schema or checks it statically, and whether its `Foreach` runs in parallel: not on the page read. A hands-on install would settle it, and it decides how much of GraphScene's "checked file" advantage survives.
- LlamaIndex Workflows' current nesting API (the `add_workflows` route is gone).
- Whether any team outside DevScene runs agents as CLI sessions under a checked graph; a quickstart published with extraction would be the first evidence.
- Whether to record "why GraphScene, not LangGraph" as its own decision document before extraction (section 6).

## Fork verdict

GraphScene is a sound, well-tested control-flow walker for agent pipelines (about 4,900 source and 9,100 test lines), not a general flow-graph library: no data state, dynamic fan-out, composition, history or Windows support. Its real advantages are a graph file checked against a shipped schema and five static checks (a graph file alone is matched by Microsoft Agent Framework's YAML workflows), review rounds as a primitive, the undelivered class with its breaker and per-set STOP / PAUSE / cap (per-node retry is matched by LangGraph), and a CLI step mode; provider neutrality is shared by all. Adopt before extraction: a SQLite store with history, an event callback over passages, a Mermaid renderer and a function-node convenience executor; build subgraphs, dynamic fan-out, replay and Postgres later, when #425's flows demand them; keep typed data state and a debugger UI out of GraphScene. `docs/second-runtime-port-decision.md`'s "second source of truth" still holds for DevScene but not for adopters, which is why the store comes first. Honestly, GraphScene's standalone audience is probably small to none: it is DevScene's internal engine, with an unproven niche in CLI-session agent review pipelines. Confidence: high on capabilities (primary docs, a few Unverified), low on audience (no outside evidence).

## Review response

Each finding of `reviews/01-graphscene-comparison.md` was checked against its source on 2026-11-29 before applying.

- **Must Fix, Microsoft Agent Framework declarative workflows: applied.** Confirmed on the Learn page (package, `WorkflowFactory`, actions; no documented schema or static check). Added to sections 2, 3 and 7; the advantage is restated as a schema-validated, statically checked file with review rounds; verdict qualified. GitHub stars not given: `gh api repos/microsoft/agent-framework` returned 404. Step Functions and Serverless Workflow added as Unverified, one line (Nice to Have).
- **LangGraph `RetryPolicy`: applied**, confirmed on the fault-tolerance page; section 4 and the verdict narrowed to the undelivered class, breaker and per-set checks.
- **Burr persisters: applied**, confirmed on the persister reference.
- **Burr version: applied**, `apache-burr` 0.43.0, 2026-08-25, confirmed on PyPI.
- **Temporal reset: applied**, confirmed on the event page.
- **LlamaIndex drawing: applied**, confirmed. **Nesting via `add_workflows`: not applied as written.** The cited page now 404s, and LlamaIndex issue #19839 says `add_workflows` was deprecated and removed from `workflows-py`; the cell reads "Partial (workflow run inside a step)", current API Unverified. The Mermaid differentiator was weakened as suggested.
- **Studio key: applied**, confirmed on the local-server page.
- **pydantic-graph persistence wording: applied**; "V1" now labelled Inference.
- **Provider-neutrality label: applied** (Inference).
- **Temporal streaming: applied**, "Partial (Queries, pull)".
- **"Every durable competitor": applied**, libraries named.
- **Nice to Have: 21 modules applied** (confirmed with the given command); **#425 Authoring applied**; **length applied**, trimmed with the stream-mode list dropped. The file stays slightly over 4,000 words with this section.

