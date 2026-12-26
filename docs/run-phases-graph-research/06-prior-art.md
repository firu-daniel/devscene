# Run phases on graphs research — How other engines solve the five problems

**Who reads this:** whoever writes the synthesis over forks 01–05, and the maintainer weighing their proposals against what other engines already do. **It owns:** what workflow engines and agent orchestrators do about phase handover and resume, deterministic steps as nodes, recording an effect together with its record, replacing a coordinator's judgement, loops and parallel sets sized at run time, exclusive resources, and nested workflows as set members; which of those patterns need a server or database GraphScene does not have. **It does not own:** a proposal for any one **Decide first** item (forks 01–05), or DevScene code beyond the GraphScene facts needed to compare.

## How this was researched

**Date and route.** Written and revised on 2026-12-01 on branch `chore_run_phases_graph_research`, without reading forks 01–05. Every web source was retrieved on **2026-12-01**. Route: issue #504 and the brief; `graphscene/README.md` and `graphscene/src/graphscene/model/` for the baseline; then primary docs. Where a rendered page failed or redirected, I read the docs' source on GitHub with `gh api`: `langchain-ai/docs` (`src/oss/langgraph/*.mdx`, cited below as `lg/<file>`), `langchain-ai/langgraph`, `argoproj/argo-workflows` (`docs/`, `examples/`) and `temporalio/samples-go`. A maintainer note asked mid-fork for subgraphs and nesting; §6 and `## What transfers` answer it.

**Sources (URLs).** LangGraph: `lg/checkpointers.mdx`, `lg/fault-tolerance.mdx`, `lg/graph-api.mdx`, `lg/graph-api-send-command.mdx`, `lg/use-subgraphs.mdx`, `langgraph: libs/langgraph/langgraph/_internal/_constants.py`. Temporal: https://docs.temporal.io/workflows, /activity-definition, /encyclopedia/retry-policies, /encyclopedia/detecting-activity-failures, /workflow-execution/continue-as-new, /child-workflows, /design-patterns/saga-pattern.md. Step Functions: https://docs.aws.amazon.com/step-functions/latest/dg/ pages `concepts-error-handling.html`, `connect-to-resource.html`, `redrive-executions.html`, `state-map.html`, `state-map-inline.html`, `state-map-distributed.html`, `concepts-nested-workflows.html`. Argo: https://argo-workflows.readthedocs.io/en/latest/ (`synchronization/`, `walk-through/loops/`, `walk-through/dag/`, `retries/`, `cli/argo_retry/`), source `docs/synchronization.md`, `docs/deprecations.md`, `docs/walk-through/daemon-containers.md`, `docs/walk-through/exit-handlers.md`, `examples/dag-nested.yaml`, `examples/loops-arbitrary-sequential-steps.yaml`. Airflow: https://airflow.apache.org/docs/apache-airflow/stable/ (`authoring-and-scheduling/dynamic-task-mapping.html`, `administration-and-deployment/pools.html`, `core-concepts/dags.html`, `howto/setup-and-teardown.html`). Prefect: https://www.prefect.io/docs/v3/ (`advanced/transactions`, `concepts/global-concurrency-limits`, `concepts/flows`). Restate: https://docs.restate.dev/foundations/key-concepts, /foundations/handlers.md. DBOS: https://docs.dbos.dev/architecture. Inngest: https://www.inngest.com/docs/learn/how-functions-are-executed. Microsoft Agent Framework: https://learn.microsoft.com/en-us/agent-framework/workflows/checkpoints, /agent-framework/concepts/workflows/executors, /agent-framework/workflows/as-agents. Claude Agent SDK: https://code.claude.com/docs/en/agent-sdk/sessions. Aider: https://aider.chat/docs/git.html.

**Three kinds of statement.** **Documented**: a source above states it (quotes are verbatim). **Inference**: my own conclusion. **Unverified**: no source checked states it, or only a secondary one does. An unlabelled sentence that names a source is Documented.

**Searches that found nothing usable.** No primary doc on: Argo, Prefect or Temporal resuming a partly finished nested workflow; an agent orchestrator sequencing delivery phases from a committed ledger. Dagster was read but dropped in revision as redundant with Airflow.

---

## 0. The baseline

- GraphScene "keeps no state of its own: a walk's state is written only where the caller's `StateStore` puts it" (`graphscene/README.md:43`); `FileStateStore` writes through `os.replace` under `fcntl.flock` (`graphscene/src/graphscene/adapters/state_file.py:7-10`).
- "A `WalkState` is a position, never a history" (`graphscene/src/graphscene/model/walk_state.py:9`). It holds one `node` and one `open_round` (`walk_state.py:55-66`).
- Three node kinds, `Literal["dispatch", "round", "terminal"]` (`graphscene/src/graphscene/model/flow_graph.py:15`); a round fans out to its declared `gates` (`flow_graph.py:133`), fixed when the graph is written. Executors' side effects "must be repeatable" (`graphscene/src/graphscene/model/execution.py:30-31`).

---

## 1. Driver shape: sequencing stages and handing state over

| Engine | Saved progress | Store | Server or DB needed |
|---|---|---|---|
| LangGraph | A checkpoint per super-step, plus per-node "pending writes" | Checkpointer (memory, SQLite, Postgres) | No server |
| Temporal | Event history; workflow code replayed against it | Temporal service | Yes |
| Restate / DBOS / Inngest | A journal of finished steps; the function re-runs and skips them | Server / Postgres / service | Yes (DBOS: Postgres, no orchestrator) |
| Step Functions | Execution history; redrive restarts at the failed state | AWS | Yes |
| MS Agent Framework | A checkpoint "at the end of each superstep" | Memory, file, Cosmos DB | No, with `FileCheckpointStorage` |
| GraphScene | One `WalkState` position | One JSON file | No |

LangGraph: "When a graph node fails mid-execution at a given super-step, LangGraph stores pending checkpoint writes from any other nodes that completed successfully at that super-step. When you resume graph execution from that super-step you don't re-run the successful nodes" (`lg/checkpointers.mdx:29`). Step Functions redrive: successful steps "are not rerun".

**Hand-over patterns.**
1. **Continue-As-New** (Temporal): a workflow can "checkpoint your Workflow's state and start a fresh Workflow"; the new execution "has the same Workflow Id, but a different Run Id, and starts its own Event History". Child workflows "do not carry over" across it.
2. **Drain at a boundary, resume on the same id** (LangGraph `RunControl.request_drain()`, `langgraph>=1.2`): a node mid-execution "Runs to completion. Drain takes effect on the next superstep"; resume is `invoke(None, config)` on the same `thread_id` (`lg/fault-tolerance.mdx` → `## Graceful shutdown`).

**Inference.** Continue-As-New is the closest model for a GitHub job ending and a new one continuing from the pushed branch: only a small, explicit state crosses, chosen by the author and re-read by the new run. In DevScene that state is the committed ledger. Its other lesson is that nothing in flight crosses. The node-boundary stop gives that; the time-based backstop does not, because it can cut a node mid-run. For that case the rule below applies.

**Lost store.** No engine checked documents resuming after losing its own store. LangGraph states the rule for one effect: "Treat missing local state as unknown, not as proof the effect did not happen. Query the provider for the operation's status before compensating or continuing" (`lg/fault-tolerance.mdx:375`). **Inference:** DevScene's case (walk state gone; branch and ledger pushed) applies that rule to a whole phase, with the branch as "the provider". It has no direct template.

**Graph change across a resume.** LangGraph resumes on "the graph you compile now" (`lg/graph-api.mdx:340`); Step Functions says "you must start a new execution if you update your state machine definition".

**Agent harnesses.** The Claude Agent SDK persists "the **conversation**, not the filesystem", and for resuming elsewhere advises: "Don't rely on session resume. Capture the results you need ... as application state and pass them into a fresh session's prompt. This is often more robust". Aider commits every edit: "Whenever aider edits a file, it commits those changes". **Inference:** both match #504's choices: a fresh session per node, and git commits as the unit of saved progress.

---

## 2. Function nodes

| Engine | Declaration | Bound by | On failure |
|---|---|---|---|
| LangGraph | Any "sync or async function" via `add_node` | Python object | `retry_policy=RetryPolicy(...)`, then `error_handler`, which may route with `Command` |
| Temporal | An activity: "a normal function or method that executes a single, well-defined action" | Type name on a worker | Retried by default; `non_retryable` errors never |
| Step Functions | `Task` state with a `Resource` URI | ARN | `Retry`, then `Catch` → `Next` |
| Argo | Container template | Template name | `retryStrategy` (`limit`, `retryPolicy`, `expression`) |

**Inference.** A JSON graph cannot hold a Python object, so a provider-neutral graph names its callable, as Step Functions (`Resource`) and Argo (`template`) do. The host binds names and is checked at run start, the way GraphScene already refuses an unprovided hook ("`the graph names hook '<name>', which the hook host does not provide`", `graphscene/README.md:12`).

**The contract every engine states.**
- At least once: "A retry re-runs the entire node function from the start. That gives at-least-once semantics" (`lg/fault-tolerance.mdx:279`); "Because Activities may be retried, these functions may be executed more than once" (Temporal activity-definition).
- A key from durable state: "The key is reproducible from durable state" (`lg/fault-tolerance.mdx:370`); Temporal suggests "a combination of the Workflow Run ID and the Activity ID".
- Check before acting: "Prefer idempotency keys, upserts, or read-before-write checks" (`lg/graph-api.mdx:338`). Prefect: "If a record already exists at the key location the transaction considers itself committed."
- Permanent failures are not retried: "it is better to surface them than to retry them" (Temporal retry-policies), via `non_retryable`.

**Inference.** #504's recorded contract (single effect, idempotent, check before acting) is the consensus. Engines add one thing #504 does not name: a **non-retryable** class distinct from `infra`, for failures retry cannot fix (a refused push).

**Long-running and lifetime-spanning steps.**
- Detached job: Temporal says "For Activities, your operation should either complete within a few minutes or it should heartbeat" (activity-definition.md:374), and a heartbeat "can include an application layer payload that can be used to save Activity Execution progress" (detecting-activity-failures). Step Functions `.waitForTaskToken` pauses until `SendTaskSuccess` / `SendTaskFailure`, with `HeartbeatSeconds`. **Inference:** the gate worker maps to "start node records a handle; wait node awaits it". That also gives each node one effect.
- A resource that lives across several nodes (the QA dev server): Airflow setup/teardown tasks: "A teardown task will run if its setup was successful, even if its work tasks failed" (setup-and-teardown). Argo daemon containers "will be *automatically destroyed* when the workflow exits the template scope in which the daemon was invoked", and "their existence can persist across multiple steps" (`docs/walk-through/daemon-containers.md`). Argo exit handlers run "irrespective of success or failure". **Inference:** the generic form is a teardown node bound to a setup node that runs on every exit path of the enclosed region, failures included.
- Best-effort steps (Phase D except D.1): Airflow trigger rule `all_done` ("All upstream tasks are done with their execution", dags page); Argo `continueOn` ("if a workflow should continue even if a task or step fails/errors", `ContinueOn` API doc); Step Functions `Catch` with `States.ALL` → `Next`. **Inference:** in GraphScene this needs no new feature: a best-effort node routes both its success and its failure outcomes to the next node, and the failure is recorded.

---

## 3. Commit, push and record

The problem is doing an effect and recording that it happened, with no window where one exists without the other.

| Pattern | Where | Needs |
|---|---|---|
| Journal "step done" atomically with the position | Temporal, Restate, DBOS, Inngest | A server or DB |
| Pending writes per node | LangGraph | A checkpointer |
| A record at a key; skip if present | Prefect transactions | Result storage |
| Idempotency key on the external call | Temporal, LangGraph | A system that honours keys |
| Saga: compensation registered before the effect | Temporal; LangGraph error handlers | Undoable effects |
| Effect and record are one object | Aider (the commit is the record) | One store holding both |

Temporal registers compensation before the activity because "a credit card may be charged but the Activity fails before returning success", and says to "Make all compensations idempotent"; sagas fit poorly when "compensations cannot be defined" (saga-pattern.md:290). Prefect: "Once a task's transaction commits, it cannot be rolled back."

**Inference.** #504's single commit for work and tick is the last row, so nothing is left to reconcile locally. The push is a second effect on a remote that has no idempotency key. Under the single-effect contract it is its own node: commit node, then push node. The push node checks before acting (local head against remote head; push only if behind) and returns non-retryable on a refusal, which routes to a park. Sagas do not transfer: a landed commit has no acceptable undo.

**Inference.** No engine checked routes a hook's failure along edges (catchers and error handlers are per node), and GraphScene hooks propagate exceptions unchanged (`graphscene/README.md:16`): commit and push belong in nodes.

---

## 4. Replacing a coordinator's judgement

Engines split deterministic routing from world-touching steps. Temporal workflow code "has to make the same decisions when given the same history", while "Activities handle everything that interacts with the outside world", LLM invocations included. LangGraph: "Ask whether the step decides what happens next, or executes something already decided" (`lg/graph-api.mdx` → `### Choose the unit of work`). Route-changing configuration is read as data: Step Functions `Choice`, Argo `withParam` JSON, Airflow `expand()`. None of these engines reads prose to route; an LLM step returns structured output that a deterministic edge reads.

**Inference.** #504's fixed `### Run mode` grammar and an observations field in the return contract follow this pattern, and GraphScene already checks returns against a schema (`return_violations`, `graphscene/README.md:7`). For the grammar's error rule, one narrow precedent: restoring the Python `AgentExecutor`'s checkpoint state in MS Agent Framework, where "Missing known fields use their defaults … The system ignores unknown fields. A malformed known field raises `WorkflowCheckpointException`" (checkpoints page). The split between ignoring unknown keys and failing on malformed known ones is worth copying.

---

## 5. Run-time-sized loops, parallel sets and exclusive resources

### 5.1 Fan-out sized by data

| Engine | Construct | Member is a sequence | Concurrency | A member fails | Join |
|---|---|---|---|---|---|
| LangGraph | Conditional edge returns `[Send("node", arg) ...]` | If the target is a subgraph node (§6) | Unverified | Super-step fails; finished siblings kept as pending writes | Reducer, e.g. `Annotated[list, operator.add]` |
| Step Functions | `Map` with `ItemProcessor` | Yes: "the set of steps to repeat for processing each array item" | `MaxConcurrency`; `0` no limit, `1` one at a time in order | Inline: "the failure of any iteration causes the `Map` state to fail. All iterations stop when the `Map` state fails"; Distributed: `ToleratedFailurePercentage` | Output array |
| Airflow | `.expand()` / `.partial()`; `@task_group` expandable | Yes, one level: "It is not currently permitted to do task mapping nested inside a mapped task group" | Pools; `max_map_length` (1024) | Per task instance | Downstream task gets the aggregated results |
| Argo | `withItems` / `withParam` | Task template may be a DAG (`examples/dag-nested.yaml`) | `parallelism` | `failFast` | "The output of all iterations can be accessed as a JSON array" |

**Inference.** Engines express the per-entry loop and the parallel set as one construct with a cap: Step Functions `MaxConcurrency: 1` and Argo `parallelism: 1` (with `failFast: true` in `examples/loops-arbitrary-sequential-steps.yaml`) turn a map into an ordered loop. For GraphScene that means one map node over a run-time list with `max_concurrency` (1 meaning in order), not two features. A loop over waves is a map nested in a map, the outer at concurrency 1. Step Functions (an `ItemProcessor` may hold a `Map`) and Argo (Inference: nested DAG templates compose with loops) allow that depth; Airflow does not.

**Inference.** The map node needs a stated failure rule. The precedents span stop-all (Inline Map, `failFast`), let siblings finish then fail, and a tolerated threshold (Distributed Map). For units that commit on their own, "let running siblings finish, then route" keeps finished work; stop-all would waste it.

### 5.2 Partial progress of a set on resume

Step Functions redrive: Inline Map "Reschedules and redrives only those iterations that failed or aborted"; Distributed Map "redrives the unsuccessful child workflow executions". But a `Retry` on an Inline Map "applies to all three Map state iterations instead of only the failed iteration". Airflow gives mapped tasks "an integer index".

**Inference.** The shared requirement is a stable member key and completion recorded per key. GraphScene's `OpenRound.records` is already "keyed by gate" (`walk_state.py:17`); a run-time set needs the same, keyed by member. Retry should be per member, unlike the Inline Map rule.

### 5.3 Exclusive resources

| Engine | Mechanism | Lock held where |
|---|---|---|
| Airflow | Pools with slots; a task takes `pool_slots` | Unverified (page does not say) |
| Argo | `synchronization.mutexes` / `semaphores`, each a **list** (the single-valued `mutex` / `semaphore` are deprecated, `docs/deprecations.md`); "Using a mutex is equivalent to a limit `"1"` semaphore"; queue by priority, then creation time | Controller, or a SQL database shared by controllers |
| Prefect | Global concurrency limits; `concurrency` context manager; leases (default 5 minutes) renewed by the client | Prefect server |

In Argo's database mode, pending locks count only while "the controller has updated its heartbeat within the last `inactiveControllerSeconds` seconds" (default 300), yet "Held locks are never taken by another Workflow, even if the controller is inactive. You must manually intervene to release a held lock from a inactive controller" (`docs/synchronization.md:348-360`).

**Inference.** The recurring design is a resource name declared on the node or template, which the scheduler uses so it never starts a node that would only block. Argo's move to lists says a node may need several named resources at once, so GraphScene's declaration should be a list of names. The leases and heartbeats exist because Prefect's and Argo's lock holders are remote and can vanish holding the lock. A single-host `flock` "dies with its process" (`state_file.py:16`), so it needs neither.

**Inference: the real cost.** A semaphore in `execute_set` (beside the cap at `graphscene/src/graphscene/engine/set_execution.py:153`) only serialises nodes that run in one set call. The run loop runs "a `DispatchSet` as its `dispatches`, each through `execute_set`", records every record, then takes the next step (`graphscene/src/graphscene/engine/run_loop.py:13-21`). `WalkState` holds one `node` and one `open_round`. When members are short sequences (implementer, then commit), different members' commit nodes are not in one `execute_set` call unless the engine advances a position *per member* concurrently. That per-member position and concurrent stepping is the real work, and the exclusive-resource rule must span it. It is the same nested, keyed position §6 proposes.

### 5.4 Join, then a check that routes to the owner

No engine checked has this built in; the nearest is Step Functions redrive of only failed iterations. **Inference:** a check node's outcome carries a member key, and a map node can be re-entered for a subset of keys; the path-to-owner rule is the host's.

---

## 6. Subgraphs and nested workflows (maintainer request)

### 6.1 LangGraph

- **Composition.** Call a subgraph inside a node when schemas differ (a wrapper maps state in and out), or add it as a node, when it "reads from and writes to the same channels as the parent". A key shared with the parent needs a reducer there (`lg/graph-api-send-command.mdx:257`).
- **Persistence modes** (`lg/use-subgraphs.mdx:623-649, 916-925`). `checkpointer=None` (default): each call "inherits the parent's checkpointer" and "Multiple calls to the same subgraph work without conflicts, since each invocation gets its own checkpoint namespace". `checkpointer=True`: "Per-thread subgraphs do not support parallel tool calls ... This causes checkpoint conflicts because both calls write to the same namespace." `checkpointer=False`: no pause or resume.
- **Namespaces.** Subgraph nodes get "name-based namespaces automatically"; each `checkpoint_ns` level is a namespace plus a task id (`_constants.py:98-101`).
- **Resume.** Stateful subgraphs "resume inside the subgraph at the interrupted or failed node" (`lg/graph-api.mdx` → `### Choose the unit of work`). A drain requested in a subgraph "bubbles up through the parent".
- **Parallel subgraphs.** Several different subgraph nodes in one super-step run like any nodes. **Inference** (no page states it): a `Send` to a subgraph node gives a run-time-sized set of subgraph runs, each under its own task-id namespace. With pending writes, a crash should re-run only unfinished members, each from its own checkpoint. **Unverified** end to end.

### 6.2 Other engines

| Engine | Nesting | Nested workflow as member of a run-time-sized set |
|---|---|---|
| Temporal | Child workflow, own event history, Parent Close Policy | Yes (Documented: "a Parent Workflow Execution can spawn 1,000 Child Workflow Executions"; fan-out is ordinary code) |
| Step Functions | `startExecution` from a `Task`; Inline Map `ItemProcessor`; Distributed Map runs "each iteration as a child workflow execution" | Yes (Documented) |
| Argo | A task's template "can themselves be DAG or steps templates" | Yes (Inference: loops and nested templates compose; no example of the exact pair read) |
| Airflow | `TaskGroup` (tasks "live on the same original Dag"); a mapped task group | One level only (Documented limit above) |
| Prefect | Nested flow run, "a full representation ... as if it had been called separately" | Yes: "asynchronous nested flows can run concurrently with AnyIO task groups or asyncio.gather" |

**Resume of a partly finished nested member:** Step Functions redrive re-runs only failed iterations or child executions (Documented). For Temporal, Argo, Airflow and Prefect the docs read do not say (Unverified).

**Inference: two families.** (1) **Separate executions**, each with its own record and id: Temporal child, Step Functions child execution, Prefect nested flow. (2) **Inlined nesting** inside the parent's record, keyed by member: LangGraph subgraph node, Inline Map, Airflow mapped task group, Argo nested DAG. A file-backed library fits family 2: one walk-state file holding, for an open set, a position per member key. Its cost, a state file that grows with the set, is negligible at tens of members. Step Functions' Inline Map limits (40 concurrent iterations, 25,000 history entries, `state-map-inline.html`) suggest the inlined form has a ceiling; that it has one for this reason is Inference.

---

## What transfers

| Problem | Pattern most worth taking | Why | Server needed? |
|---|---|---|---|
| Driver shape | Continue-As-New's hand-over (small explicit state, re-read by the new run, nothing in flight) plus LangGraph's drain at a boundary; LangGraph's "treat missing local state as unknown" when the backstop cut a node or the walk state is lost | The committed ledger is that state; the rest is re-derived from the branch | No |
| Function nodes | A callable named in the graph, bound and checked by the host as hooks are; retry, then route (Step Functions, LangGraph); a non-retryable class distinct from `infra` (Temporal) | The only option for a JSON graph; the order is universal; non-retryable covers refusals | No |
| Long-lived resource, best-effort steps | A teardown node bound to its setup and run on every exit of the region (Airflow setup/teardown, Argo daemons and exit handlers); best-effort as "both outcomes route on" (Airflow `all_done`, Argo `continueOn`, Step Functions `Catch`) | The dev server must die on failure paths too; Phase D's best-effort steps need no new feature | No |
| Commit and push | Commit node (work and tick, one object), then a **separate push node**: check remote head before acting, refusal non-retryable and routed to park | One effect per node; no saga, a landed commit has no undo; nodes because no engine routes hook failures | No |
| Orchestrator judgement | Route on parsed data; LLMs inside nodes with schema-checked returns; for the grammar, ignore unknown and fail on malformed known keys | Mainstream (Temporal, LangGraph); the error split has one narrow precedent (MS agent executor state) | No |
| Run-time sets and exclusivity | One map node: run-time list, member key, `max_concurrency` (1 = ordered loop), per-key progress, per-member retry, a stated member-failure rule (let running siblings finish, then route); nodes declare a **list** of exclusive resource names, served by a semaphore in-process or `flock` across processes, spanning per-member positions | Step Functions and Argo converge on this; Argo moved to lists; server-held locks need leases a single-host `flock` does not | No |

**Subgraph as a node, usable inside a parallel set.** **Inference:** worth having in a file-backed, provider-neutral library, in the inlined form. It is a node that runs another loaded graph, with its position saved nested in the parent's walk state under a stable key (`node` alone, `node:member-key` inside a set, as LangGraph's `checkpoint_ns` does), and it can be the map node's target, so each member is a short sequence. Precedent: Step Functions and Temporal allow nested members of run-time sets (Documented), LangGraph and Argo do too (Inference), and Airflow allows one level. Where engines resume members one by one, they do it by stable key, and none of that needs a server. The same nested position is what lets an exclusive commit rule span members (§5.3). One caveat carries over from LangGraph: a nested graph that keeps state *across* calls must not run twice in parallel under one key. This question is separate from whether a host sequences its own top-level graphs: phases can stay separate top-level graphs read from the ledger and still use subgraph nodes inside a phase. Step Functions does both.

## Open questions

- A dynamic edge (LangGraph `Send`, from any node) or a dedicated map node? Every declarative engine uses a dedicated construct (Step Functions, Argo, Airflow); Temporal and Prefect fan out in code. `Send` also needs reducers on shared state, which a position-only state lacks.
- Where does the member list come from: a host call (as `PredicateHost` answers predicates) or a prior node's output? Engines use prior output; GraphScene records outcomes, not payloads.
- Graph changed between pause and resume (a release lands between two GitHub jobs): LangGraph's "the graph you compile now" or Step Functions' "same definition or start over"? The maintainer's call.
- Is non-retryable a fourth `FailureClass` or a reading of `agent` for function nodes? Naming only.
- How LangGraph resumes a `Send`-to-subgraph set mid-subgraph after a crash was not checked in a run.

## Fork verdict

The engines converge on a saved position between nodes, at-least-once idempotent steps, retry then route, a capped map over a run-time list with stable member keys, and nested members, and #504's recorded decisions match that consensus. What does not transfer leans on a server: journaled replay, server-held locks with leases, separate child executions. No engine resumes from its effects after losing its own store, so the ledger-as-record design rests on LangGraph's "query the provider" rule, not a template. Confidence is high for documented behaviour, medium for parallel-subgraph and nested-member resume.

## Review response

- MF1: applied in part. The Argo mutex, Argo held-lock and Temporal saga quotes are now verbatim from the source (`docs/synchronization.md:132, 359-360`; saga-pattern.md:290). The heartbeat quote is verbatim and stays: it is on `activity-definition.md:374`, not on the detecting-activity-failures page I had cited, so the citation is fixed rather than the quote dropped.
- MF2: applied. §5.3 and `## What transfers` now use `synchronization.mutexes` / `semaphores`, cite `docs/deprecations.md`, and declare a list of resource names.
- SF1: applied. §5.3 gives the real cost (per-member positions stepped concurrently, citing `run_loop.py:13-21` and `walk_state.py:55-66`) as Inference, tied to §6 and `## What transfers`.
- SF2: applied. The claim is narrowed per engine, and Airflow's one-level limit is quoted in §5.1 and §6.2.
- SF3: applied. §2 adds Airflow setup/teardown, Argo daemon containers and exit handlers (dev server), and Airflow `all_done`, Argo `continueOn` and Step Functions `Catch` (best-effort steps). `## What transfers` has a row for them.
- SF4: applied. The push is a separate node that checks the remote head before acting and returns non-retryable on a refusal (§3 and `## What transfers`).
- SF5: applied. §5.1 has a "member fails" column (Inline Map stop-all, `ToleratedFailurePercentage`, `failFast`), and `## What transfers` states a rule.
- SF6: applied. (a) is scoped to the Python `AgentExecutor` checkpoint state. (b): the as-agents page's line "Workflow agents can be nested within other workflows" was checked; the Microsoft row was then dropped from §6.2 under SF7(d).
- SF7: applied. Sources are merged into one list, and §1.4, §5.3, §6.1, §6.2, §4, §1.2, §0 and the verdict are trimmed as named. Dagster and Microsoft are out of §6.2, and the resume column is collapsed to one sentence. Dagster is also dropped from §5 (redundant with Airflow). Body is about 4,100 words (`wc -w`); the Review response adds about 390.
- NtH1: applied (`55-66`; §0 now names only `node` and `open_round`).
- NtH2: applied. The limits cite `state-map-inline.html`, and "for the same reason" is marked Inference.
- NtH3: applied. The text now says "an integer index", and `max_active_tis_per_dag` is dropped as a per-map cap.
- NtH4: applied (canonical Microsoft Learn paths).
- NtH5: applied ("every declarative engine"; Temporal and Prefect fan out in code).
- NtH6: applied (`inactiveControllerSeconds`, default 300, in §5.3).
- Hard-case note (backstop leaves a node in flight): applied in §1 and in the driver-shape row.
