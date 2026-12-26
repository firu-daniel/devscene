# TraceScene research — How trace products and standards do this

**Who reads this:** whoever writes the synthesis over forks 01–05, and the maintainer weighing what TraceScene should be against what existing trace products and standards already do. **It owns:** what the OpenTelemetry GenAI semantic conventions, Langfuse, Arize Phoenix with OpenInference, OpenLLMetry / Traceloop, LangSmith, Claude Code's own telemetry with the Claude Agent SDK, and local-first trace stores and viewers record, how data reaches each, what they store it in and what they ship as; how each runs in three deployment shapes (local and file-backed; self-hosted by the adopter; hosted by the maintainer); and the outside engineer's answer to "a separate neutral trace package, or an exporter inside the harness, and when". **It does not own:** an inventory of DevScene's own records (fork 01), GraphScene's emission design (fork 02), the package map (fork 04) or the branch record (fork 05). It did not read those forks.

## How this was researched

**Date and route.** Written on 2026-12-15 on branch `chore_tracescene_research`, without reading forks 01, 02, 04 or 05; revised the same day after review. Every web source was retrieved on **2026-12-15**. Route: issue #621 and `_brief.md`; five repository files for DevScene's situation (§0); then primary docs and source. The opentelemetry.io GenAI pages now show only a "Moved" notice, so the conventions were read from their new repository with `gh api` (`open-telemetry/semantic-conventions-genai`, cited as `genai:<path>`, branch `main`); other GitHub sources are cited as `<owner>/<repo>:<path>`. Mid-fork the maintainer changed the framing ("Hosting is not ruled out", `_brief.md:29`), so §8 weighs three deployment shapes instead of treating no-hosting as a rule.

**Sources, one line per product** (each also cited inline):
- OpenTelemetry: `open-telemetry/semantic-conventions-genai`, `opentelemetry-specification`, `opentelemetry-proto`, `opentelemetry-collector-contrib`; https://www.w3.org/TR/trace-context/.
- Langfuse: https://langfuse.com/docs/ (data model, observation types, compatibility), /integrations/native/opentelemetry, /self-hosting, /pricing; `langfuse/langfuse:LICENSE`.
- Phoenix / OpenInference: https://arize.com/docs/phoenix/self-hosting (configuration, architecture); `Arize-ai/phoenix`, `Arize-ai/openinference`.
- OpenLLMetry: `traceloop/openllmetry`; https://www.traceloop.com/docs/openllmetry/tracing/annotations.
- LangSmith: https://docs.langchain.com/langsmith/ (observability-concepts, self-hosted, trace-with-opentelemetry).
- Claude Code: https://code.claude.com/docs/en/monitoring-usage, https://code.claude.com/docs/en/agent-sdk/observability.
- Local viewers: `CtrlSpice/otel-desktop-viewer`, `ymtdzzz/otel-tui`.

**Three kinds of statement.** **Documented**: a source states it (quotes are verbatim). **Inference**: my own conclusion. **Unverified**: no source checked states it, sources disagree, or only a secondary source says it. An unlabelled sentence that names its source is Documented.

**Searches that found nothing usable.** No primary doc for: a trace product that reads an application's own run records and derives spans from them; Langfuse's or Phoenix's handling of a child span whose parent arrives late, or of a re-sent span with an id already stored; whether Langfuse turns an OTel log event into a score; LangSmith's local or offline mode.

---

## 0. DevScene's situation, in one paragraph

The roadmap's *Trace export* row reads "Per-run logs converted to OpenTelemetry GenAI spans or Langfuse traces", with TraceScene "a standalone repository that does the export" as "one possible shape", and leaves open "whether a separate product helps more than an export inside the harness" (`ROADMAP.md:86`). GraphScene keeps a walk's state "through a `StateStore` the caller supplies" (`graphscene/README.md:7`). An earlier decision ruled out "hosted tracing" for "legal exposure and accountability" (`docs/paid-team-layer-research.md:32`) and listed TraceScene as "Free locally" (`:185`); for this research hosting "is not ruled out" and three shapes are weighed (`_brief.md:29`). An earlier fork rated "an event callback over every step and passage" as needed "for tracing (TraceScene)" (`docs/scene-integration-layer-research/01-graphscene-comparison.md:107`). The scenes never use one another; only DevScene's hosts and bridges use them, and mappings between scenes live on DevScene's side, though a scene may offer generic support any adopter would use, such as an ingestion interface or an event callback (`_brief.md:24`). **Inference:** the harness is a CLI-run, file-backed orchestrator of many `claude -p` sessions per run, launched locally by a watcher or in a remote job; in its default shape no server exists to receive spans.

## 1. OpenTelemetry GenAI semantic conventions

**Stability, as the source gives it today.** The opentelemetry.io page reads "GenAI semantic conventions have moved to the OpenTelemetry GenAI semantic conventions repository" (https://opentelemetry.io/docs/specs/semconv/gen-ai/). The new repository's top document states "**Status**: [Development]" (`genai:docs/README.md`), as do the agent-span, tool and event documents, and nearly every attribute carries a Development badge (`genai:docs/gen-ai/gen-ai-agent-spans.md`). The first standalone release, `v0.1.0`, was published 2026-11-21; it "Lists changes since semantic-conventions v1.41.0 … Depends on semantic-conventions v1.45.0" and opens with a long "Breaking changes" section (`genai:CHANGELOG.md`). It also removes "the `OTEL_SEMCONV_STABILITY_OPT_IN` transition guidance" that the main-repo text had given (`gen_ai_latest_experimental`, semantic-conventions `v1.41.0` `docs/gen-ai/README.md`). **Inference:** no stable GenAI convention exists on 2026-12-15; any mapping written now will be rewritten at least once.

**What it records.** Each operation is a span with `gen_ai.operation.name`. Registry span types (`genai:docs/README.md → ## Model`, `## Agents`):

| Registry span type | Kind | Meaning | Source |
|---|---|---|---|
| `gen_ai.create_agent.client` | `CLIENT` | create an agent at a remote service | `gen-ai-agent-spans.md:34` |
| `gen_ai.client.invoke_agent` | `CLIENT` | "GenAI agent invocation over a remote service" | `client-invoke-agent.md:38-75` |
| `gen_ai.invoke_agent.internal` | `INTERNAL` | "an in-process GenAI agent, workflow, or framework entrypoint invocation" | `gen-ai-agent-spans.md → ### Invoke agent internal span` |
| `gen_ai.plan.internal` | `INTERNAL` | "an agent planning or task decomposition phase" | `gen-ai-agent-spans.md:592` |
| `gen_ai.execute_tool` | `INTERNAL` | one tool execution | `execute-tool.md:30` |
| `gen_ai.client.inference` | client | one model call | `client-inference.md` |

Three details bear directly on a graph-walking harness (`gen-ai-agent-spans.md → ### Invoke agent internal span` unless noted):

- **Workflows are agents now.** v0.1.0 "Merge[s] the `invoke_workflow` span into `gen_ai.invoke_agent.internal` … `gen_ai.operation.name` stays `invoke_workflow`. Replace `gen_ai.workflow.name` with `gen_ai.agent.name`" (`genai:CHANGELOG.md`). `invoke_workflow` applies "when the application defines the control flow, for example LangGraph `StateGraph`"; `invoke_agent` "when an LLM drives the control flow through tool calls". For a remote agent, "refer to the `gen_ai.client.invoke_agent` span".
- **Nesting.** "Workflows defined by the application SHOULD be reported even when nested, for example a sub-graph invoked as a node of another graph."
- **Identity.** `gen_ai.conversation.id` is "The unique identifier for a conversation (session, thread)", "Conditionally Required … If and only if the instrumented library has one readily available, or the user application provides one".

**Reviews and gates.** The only quality record is a log event, `gen_ai.evaluation.result`, with `gen_ai.evaluation.name` (Required) and `gen_ai.evaluation.score.label` (examples include "`pass`; `fail`"); "Events are in-development and not yet available in some languages" (`genai:docs/gen-ai/gen-ai-events.md`).

**Costs.** "Don't sum `gen_ai.usage.*` over all spans without filtering by operation name … Agent and inference spans can report the same tokens" (`genai:docs/README.md → ## How to aggregate token usage`). No currency-cost attribute was found in the documents read (**Unverified** that none exists).

**Wire and timing.** The conventions are names; they ride on OTLP, whose trace and JSON encodings are Stable (`open-telemetry/opentelemetry-proto` README maturity table). A span's start timestamp "SHOULD only be set when span creation time has already passed" (`opentelemetry-specification:specification/trace/api.md:411-413`), and an end timestamp may be set explicitly (`api.md:675`). W3C Trace Context, a Recommendation, defines the trace-id as "a 16-byte array" and the parent-id as "an 8-byte array", all-zero invalid, carried as `traceparent: 00-<trace-id>-<parent-id>-<flags>` (https://www.w3.org/TR/trace-context/). **Inference:** a harness can mint ids itself and write spans after the fact; the result is a valid trace.

## 2. Langfuse

**Model.** Observations are "the individual steps of your application"; a trace "represents a single request or operation", grouping observations that share a `trace_id`; "Sessions are used to group traces that are part of the same user interaction" (https://langfuse.com/docs/observability/data-model). Scores are a separate record.

**Ingestion.** Traces and observations arrive by OTLP: "Langfuse can receive traces on the `/api/public/otel` (OTLP) endpoint", over "`HTTP/JSON` and `HTTP/protobuf`"; "`gRPC` is not supported yet". "A recognized `langfuse.observation.type` always wins"; `langfuse.session.id`, `session.id` and `gen_ai.conversation.id` set the session, "the first listed wins"; trace-level attributes "need to be present on each span in the trace, not only on the root span"; "Langfuse also requires that a root span is sent to our backend to ensure that a trace is created correctly" (https://langfuse.com/integrations/native/opentelemetry). The legacy trace and observation API is gone on Cloud ("Langfuse Cloud stopped accepting them on November 16, 2026") and rejected on self-hosted v4 in `events_only` mode, but **score** ingestion stays: "Direct scores ingestion" (`/api/public/scores`) and "SDK scores ingestion" are marked Full on Cloud v4 (https://langfuse.com/docs/compatibility). Whether Langfuse turns a `gen_ai.evaluation.result` log event into a score is **Unverified**; the OTel page documents span mapping only.

**Store and operation.** Web and worker containers, "PostgreSQL … for transactional workloads", "ClickHouse … stores traces, observations, and scores", Redis/Valkey "for queue and cache", S3/blob "to persist all incoming events" (https://langfuse.com/self-hosting). Docker Compose "is for local use and for a single test VM", needs "at least 4 cores, 16 GiB memory, 100 GiB disk", and "has no high availability, scaling or backup"; "For production, use Kubernetes (Helm) or the AWS, Azure or GCP guides" (…/self-hosting/deployment/docker-compose). MIT outside `ee/`, © ClickHouse, Inc. (`langfuse/langfuse:LICENSE`). Cloud tiers run from free to $2,499/month plus usage; a GDPR DPA on all plans, SOC 2 / ISO 27001 on paid ones (https://langfuse.com/pricing).

## 3. Arize Phoenix and OpenInference

**OpenInference** is a convention, not a store. "Every OpenInference trace is a valid OTLP trace." "OpenInference adds no new signal or wire format" (`Arize-ai/openinference:spec/README.md`). It classifies spans by `openinference.span.kind`, eleven kinds including `CHAIN` ("A link between application steps, or the start of a request"), `AGENT`, `TOOL`, `LLM` and `EVALUATOR` (`spec/general/span-kinds.md`). Apache-2.0.

**Phoenix** is the server and UI: `pip install arize-phoenix`, `phoenix serve` (`Arize-ai/phoenix:README.md`). "By default Phoenix starts with a file-based SQLite database in a temporary folder"; PostgreSQL is the alternative; the UI and an HTTP `/v1/traces` endpoint ("Accepts traces in OpenTelemetry OTLP format (Protobuf)") are on 6006, "the gRPC OTLP trace collector" on 4317 (https://arize.com/docs/phoenix/self-hosting/configuration). Self-hosted, it "is a containerized application"; SQLite suits "local development and single-user deployments", PostgreSQL is "Recommended for production"; it "scales horizontally by deploying multiple instances"; "A single Phoenix instance represents one tenant"; auth by API key, password, OIDC or LDAP (…/self-hosting/architecture). No sizing is given (**Unverified**). Licence ELv2 (`LICENSE`); "free to self-host with no feature limitations"; the vendor-hosted product is Arize AX.

**Inference.** Phoenix is the lightest full product: one process and a SQLite file for one person, a container and PostgreSQL for a team. It must be running when spans arrive. Its documented HTTP endpoint names protobuf only; an OTLP/JSON push to it is **Unverified**.

## 4. OpenLLMetry / Traceloop

"Open-source observability for your GenAI or LLM application, based on OpenTelemetry … a set of extensions built on top of OpenTelemetry"; started with `Traceloop.init()`; Apache-2.0; over 20 OTLP destinations (`traceloop/openllmetry` README). Structure comes from decorators `@workflow`, `@task`, `@agent`, `@tool` (traceloop.com annotations page), which set `traceloop.span.kind` (`workflow`, `task`, `agent`, `tool`, `unknown`) and `traceloop.workflow.name` (`packages/opentelemetry-semantic-conventions-ai/opentelemetry/semconv_ai/__init__.py:121-122, 381-386`).

**Inference.** The clearest "neutral library, no store": it owns instrumentation and a vocabulary and hands storage to any OTLP backend. Its `workflow / task` kinds predate GenAI's `invoke_workflow` and now overlap it — the cost of fixing a vocabulary before the standard settles.

## 5. LangSmith

Runs, traces, threads and feedback (https://docs.langchain.com/langsmith/observability-concepts); self-hosting is "an add-on to the Enterprise plan" on Kubernetes with PostgreSQL, Redis, ClickHouse or SmithDB, and blob storage (…/self-hosted). Its OTLP endpoint is asynchronous and order-tolerant: "a child can arrive before its parent, in a separate request, and still link correctly", but "A span whose parent is never sent to LangSmith is dropped", the endpoint "returns `200`" before processing, and on self-hosted deployments the waiting window is "`REDIS_RUNS_EXPIRY_SECONDS` (default 12 hours)" (…/trace-with-opentelemetry).

## 6. Claude Code's telemetry and the Claude Agent SDK

**What it records.** Metrics (`claude_code.cost.usage` in USD, `claude_code.token.usage`), log events (`claude_code.api_request`, `claude_code.tool_result`), and "optionally distributed traces"; every record carries `session.id` (https://code.claude.com/docs/en/monitoring-usage). Traces are "Traces (beta)", "off by default", and need `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1` with `OTEL_TRACES_EXPORTER`. Spans: `claude_code.interaction` → `claude_code.llm_request`, `claude_code.tool` (→ `.blocked_on_user`, `.execution`), `claude_code.hook`; subagent spans "nest under the parent's `claude_code.tool` span". "Claude Code doesn't set `gen_ai.usage.*` attributes"; the page shows how to map its cache counts onto them yourself. "Tracing is in beta. Span names and attributes may change between releases" (https://code.claude.com/docs/en/agent-sdk/observability).

**Delivery.** Exporters are `otlp`, `console` or `none`; the SDK "does not produce telemetry of its own" — it runs the CLI as a child process and "the CLI exports directly to your collector", configured by environment variables including `OTEL_EXPORTER_OTLP_HEADERS`. Through the SDK "Do not set `console`" (stdout is the message channel). "The CLI fails silently on export errors by default", and "If your process is killed before the CLI shuts down, anything still in the batch buffer is lost" (agent-sdk/observability). Files exist only for raw API bodies (`OTEL_LOG_RAW_API_BODIES=file:<dir>`, monitoring-usage); spans have no file exporter.

**Parent context.** "In Agent SDK and non-interactive sessions started with `-p`, Claude Code also reads `TRACEPARENT` and `TRACESTATE` from its own environment when starting each interaction span … so Claude Code's spans appear as children of the caller's distributed trace." The interaction span's `parent.source` (`env` or `none`) "Requires Claude Code v2.1.268 or later"; Bash subprocesses inherit `TRACEPARENT` (monitoring-usage).

**Inference.** A harness that launches `claude -p` builds only the spans above a session and puts the session span's context in the child's `TRACEPARENT`; Claude Code hangs its interaction, model and tool spans beneath. The price: an OTLP receiver must be listening during the session, and a killed session loses its buffer.

## 7. Local-first stores and viewers

| Tool | Store | In | Ships as | Source |
|---|---|---|---|---|
| Collector `fileexporter` / `otlpjsonfilereceiver` | newline-delimited OTLP JSON file, and back | OTLP / file | collector components, "[alpha]: traces, metrics, logs" | `opentelemetry-collector-contrib:exporter/fileexporter/README.md`, `receiver/otlpjsonfilereceiver/README.md` |
| OTLP File Exporter (SDK spec) | OTLP JSON lines | SDK | "**Status**: [Development]", "a placeholder" | `opentelemetry-specification:specification/protocol/file-exporter.md` |
| `otel-desktop-viewer` | DuckDB, `current.duckdb`, 2 GB cap | OTLP 4317/4318; "drag an OTLP JSON file onto the window" | desktop app + queryable CLI + agent skill, Apache-2.0 | `CtrlSpice/otel-desktop-viewer` README |
| `otel-tui` | memory | OTLP 4317; `--from-json-file` | terminal app, Apache-2.0 | `ymtdzzz/otel-tui` README |

**Inference, across §2–§7.** Three patterns hold:
1. **The trace wire is OTLP.** Every store takes it; Langfuse retired its own trace API for it (scores keep a native API). An export to Langfuse, Phoenix or LangSmith is one OTLP export plus a few destination attributes.
2. **Convention, producer and store are separate deliverables.** OTel splits spec from SDK, Arize OpenInference from Phoenix, Traceloop OpenLLMetry from its platform. The neutral, reusable part is the convention plus the code that *produces* spans.
3. **Nobody reads an application's records.** Every product is fed. The only file readers read OTLP JSON, not application formats.

## 8. Three deployment shapes

As `_brief.md:29` asks. Facts from §2–§7; judgements are **Inference**.

| | (a) Local, file-backed | (b) Self-hosted by the adopter | (c) Hosted by the maintainer |
|---|---|---|---|
| What runs | harness writes an OTLP JSON file per run; opened in `otel-desktop-viewer` or `otel-tui` | Phoenix or Langfuse OSS (LangSmith: Enterprise only) in the adopter's environment; the harness pushes OTLP or a job uploads the file | a multi-tenant service; adopters push OTLP to it |
| Store | the file, beside the run or committed | SQLite / PostgreSQL (Phoenix); Postgres + ClickHouse + Redis + S3 (Langfuse) | the maintainer's database |
| Operating cost | disk | Phoenix: one container; Langfuse: ≥ 4 cores / 16 GiB / 100 GiB on a test VM, Helm for production, HA and backup the adopter's job | servers, storage, on-call, backup, billing; vendors charge free to $2,499/month plus usage |
| Who answers for the data | the adopter's own files | the adopter | the maintainer — traces carry prompts, code and tool output once content capture is on; vendors answer with a DPA on all plans, SOC 2 / ISO 27001 on paid |
| Team view | only by sharing files | yes | yes |
| Claude Code's own spans, local watcher | only if a collector or viewer listens during the run | yes: point `OTEL_EXPORTER_OTLP_ENDPOINT` at the adopter's server | yes |
| Claude Code's own spans, remote job (CI runner) | a collector started inside the job with a file exporter, its file kept as a job artifact or committed | push from the runner to the adopter's endpoint, the header (`OTEL_EXPORTER_OTLP_HEADERS`) held as a CI secret | the same push, to the hosted endpoint |
| What DevScene builds | run model, mapping, file writer, id minting (§9) | (a) plus an OTLP push or file upload; the server is an existing product | a service: ingestion, auth, tenancy, store, views, retention |

(a) and (b) need the same thing from DevScene, OTLP spans with GenAI attributes; (b) is then an endpoint and headers, and a TraceScene *server* for (b) would duplicate Phoenix and Langfuse. (c) alone needs a new product, with the accountability `docs/paid-team-layer-research.md:32` names. As long as the output is OTLP with stable ids, (a) closes off neither (b) nor (c).

## 9. Span identity: derived spans and live child spans

§1 allows spans written after the fact; §6 needs the session span's ids to exist *before* the session starts, because Claude Code pushes its child spans live under them. The two fit only if ids are fixed early. **Inference** throughout, with the sources named.

- **Mint at launch, keep in the run's records.** The harness mints the run's trace-id once, and a span-id for each node attempt and session at launch (W3C: 16 and 8 random bytes), passes `00-<trace-id>-<session-span-id>-01` as `TRACEPARENT`, and records both ids beside the session's other records. The later derivation reuses them instead of generating new ones. Writing OTLP JSON directly, rather than through an OTel SDK whose id generator picks ids at span start, keeps that simple (**Inference**; the SDK internals were not read).
- **One trace for the whole run.** A run spans many sessions, parks and resumes, and a remote job cut at its time limit and continued by a new job from the pushed branch. The trace-id therefore has to travel with the run's committed records on the branch, so that every session and every job reads it back. A per-session or per-job trace would split the run.
- **Re-export replaces, not duplicates.** Because ids are deterministic per run, a second export of the same run sends the same span ids. Whether Langfuse or Phoenix upsert on a repeated span id is **Unverified**; the file shape is safe by construction (the newer file replaces the older).
- **Late parents can drop live child spans.** If the harness sends its own spans only at the end, Claude Code's children arrive hours earlier. LangSmith documents the risk: "A span whose parent is never sent to LangSmith is dropped", it returns `200` regardless, and self-hosted buffers the child for "`REDIS_RUNS_EXPIRY_SECONDS` (default 12 hours)" (https://docs.langchain.com/langsmith/trace-with-opentelemetry). A run that parks overnight loses its sessions' detail without an error. Langfuse "requires that a root span is sent" (§2). Mitigation: send each parent span at launch with a start time, and again at close with the end time — which only works if the backend upserts by id (**Unverified**, above).
- **Which span the session is, and who carries tokens.** A `claude -p` child is out of process but not a remote service, so neither `gen_ai.invoke_agent.internal` nor `gen_ai.client.invoke_agent` fits exactly. `gen_ai.client.invoke_agent` (`CLIENT`) is the closer choice: the harness calls an agent in another process, and Claude Code's `claude_code.interaction` beneath it is the callee's view of the same session (**Inference**). Tokens: Claude Code "doesn't set `gen_ai.usage.*`" (§6), so the harness's session span is the only `gen_ai.usage.*` carrier and the "count once" rule holds under a `gen_ai` filter; Claude Code's own token attributes on `claude_code.llm_request` stay under its names. Whether Langfuse maps those into usage, and so double-counts, is **Unverified**.

## 10. The question, as an outside engineer would answer it

*For a CLI-run, file-backed, multi-session agent harness with no server, is a separate neutral trace package worth more than an exporter inside the harness, and when?* (**Inference**, resting on §1–§9.)

**What the neutral part would be.** By pattern 2, not a store or a viewer. It is the OpenInference/OpenLLMetry slot: a small host-agnostic *run model* (run, graph walk, node attempt, agent session, evaluation, cost, with the ids of §9); one mapping to OTLP spans with GenAI attributes (`invoke_workflow` for a walk and nested sub-walks, `gen_ai.client.invoke_agent` for a session, `gen_ai.evaluation.result` for a verdict) plus optional `langfuse.*` / `openinference.*` hints; and writers — an OTLP JSON file always, an OTLP/HTTP push when an endpoint is set, and for Langfuse possibly a score call.

**For a separate package.** Churn isolation: the conventions are Development and broke a dozen names in v0.1.0; Claude Code's spans are beta; every name in one place limits each rename. A second user: a harness or application outside DevScene that feeds TraceScene its own run model directly. Under the framing (`_brief.md:24`) that is never GraphScene itself: the scenes do not use one another, and any mapping from GraphScene's events into TraceScene's model lives on the DevScene side. The `TRACEPARENT` and id-minting seam is generic to any host that launches `claude -p`.

**For an exporter inside the harness first.** The mapping is small and the target single (OTLP). Derivation from records already on disk needs no new emission API and survives a killed session, whose Claude Code buffer is lost. Until a second host exists, a "neutral" model drawn from one host carries that host's shapes; OpenLLMetry's overlap with `invoke_workflow` shows the cost.

**When the package split pays.** Once any one holds: a non-DevScene user feeds it; the mapping must follow a GenAI release on its own schedule; or a non-DevScene user installs it alone (a CLI turning a directory of run records into OTLP JSON). Before that, one module owning the run model, the ids and the mapping, free of DevScene imports, gets most of the benefit.

**When a standalone repository pays.** The thresholds differ from the package's (`_brief.md:27` asks about the repository). A repository adds its own release, CI and issue tracker; it pays when the package has an outside user who should not have to clone DevScene, or when its release rhythm (following GenAI conventions) parts from DevScene's. A package inside this repository with no outside user gains nothing from a repository of its own. A skills project wrapping the exporter for any agent harness would be such an outside user.

**What not to build yet.** A trace database, a viewer, or a receiver a run must keep alive: for (a) and (b) each duplicates Phoenix, Langfuse OSS, `otel-desktop-viewer` or a collector. Own views pay only under (c), or if DevScene views (a review finding traced to its fixing commit, cost per phase) fail to render in existing viewers — a test on real exported runs, not something sources settle.

## What transfers

Per #621 question 1 (what TraceScene is) and question 2 (how data reaches it):

| Pattern | From | Why it transfers |
|---|---|---|
| **Convention-plus-producer is the neutral package; store and viewer are not** | OpenInference / Phoenix, OpenLLMetry / Traceloop, OTel spec / SDK | TraceScene is the neutral producer of spans; storage and views stay with tools adopters run (§8 shapes a, b) or a hosted service if (c) is ever taken up. |
| **Span identity minted at launch, carried on the branch** | W3C Trace Context; Claude Code inbound `TRACEPARENT`; LangSmith orphan drop | One trace per run across sessions, parks and continued remote jobs; re-export replaces; live child spans and derived parents share ids. Late parents are a documented drop risk (§9). |
| **Parent each `claude -p` session through `TRACEPARENT`** | Claude Code monitoring and Agent SDK docs | The host builds only the spans above a session; Claude Code adds model, tool and subagent spans when a receiver listens. |
| **Derive the host's own spans from records, with explicit timestamps** | `trace/api.md:411-413, 675` | TraceScene is *fed* its own run model by a host (for DevScene, its bridge), through a generic ingestion interface (its run model, or OTLP) that any adopter could feed; TraceScene never reads GraphScene's formats (`_brief.md:24`); a killed run still leaves files to export. |
| **Map a walk to `invoke_workflow` (nested likewise), a session to `gen_ai.client.invoke_agent`, a verdict to `gen_ai.evaluation.result`** | `gen-ai-agent-spans.md`, `client-invoke-agent.md`, `gen-ai-events.md` | The standard names app-defined control flow and sub-graphs; verdicts have a pass/fail label. The session choice is Inference (§9). |
| **Keep every convention name in one place; count tokens once** | v0.1.0 breaking changes; Claude Code "Span names and attributes may change"; aggregation warning | Development standard, beta source; only the harness's session span carries `gen_ai.usage.*`. |

On "reads records itself or is fed": every product is fed (pattern 3). This supports the maintainer's expectation that a host or bridge feeds TraceScene, with one refinement: TraceScene accepts its own neutral run model, ids included, and the DevScene bridge reads DevScene's records.

## Open questions

- Do Langfuse and Phoenix accept a child span whose parent arrives late, and for how long? Do they upsert a re-sent span id? Neither is documented in the pages read; a test against each settles it.
- Does Langfuse turn a `gen_ai.evaluation.result` event into a score, or must verdicts go through `/api/public/scores`?
- Do adopters want Claude Code's own spans enough to run a receiver during a run, or a collector inside a remote job? Without one, the trace stops at the session span.
- Should `gen_ai.conversation.id` be Claude Code's `session.id` (which `/clear` replaces) or a harness-assigned id?
- Which GenAI version to pin, and whether to emit `openinference.span.kind` / `langfuse.observation.type` alongside.
- Which self-hosted target to document first: Phoenix (lighter, ELv2, protobuf HTTP) or Langfuse OSS (MIT core, heavier, scores and sessions).
- Whether shape (c) is ever taken up, and whether it would hold content or structure and costs only; content capture decides most of the data-protection burden.

## Fork verdict

Every trace product checked takes OTLP. The field keeps conventions and span producers separate from stores and viewers, and the store-and-viewer layer already exists for both the local shape (OTLP JSON files in free desktop viewers) and the adopter-self-hosted shape (Phoenix, or Langfuse OSS at a much larger footprint). So TraceScene's own value is a neutral run model, a span-identity scheme and one GenAI-convention mapping, fed by a host, writing OTLP JSON files and able to push the same spans anywhere; only a maintainer-hosted shape would need a new server, with vendor-grade data obligations. The review sharpened one point into a requirement: trace and span ids must be minted at launch and carried on the branch, or Claude Code's live child spans and the harness's derived spans will not join, and a backend such as LangSmith drops orphans silently. The GenAI conventions are Development with breaking changes in their 2026-11-21 release, so any mapping is provisional. An exporter inside the harness, free of DevScene imports, is enough until a second host feeds it or the mapping needs its own release schedule; a standalone repository pays only once there is an outside user. Confidence is high for the documented product facts and medium for the thresholds and for the late-parent and upsert behaviour of Langfuse and Phoenix, which no source settled.

## Review response

- MF1: applied. New §9 (span identity): ids minted at launch and kept in the run's records, one trace-id carried on the branch across sessions, parks and continued remote jobs, deterministic ids so re-export replaces, the LangSmith orphan-drop quote with its 12-hour default and silent `200`, Langfuse's root-span requirement, and a send-at-launch mitigation conditioned on upsert (Unverified). Row added to `## What transfers`; open question added on late parents and upsert in Langfuse and Phoenix.
- SF1: applied. §2 and pattern 1 now say traces and observations are OTLP-only while score ingestion stays (compatibility page); "evaluation event → Langfuse score" is marked Unverified and is an open question.
- SF2: applied. §9 names `gen_ai.client.invoke_agent` for the session (Inference, with the reason), the overlap with `claude_code.interaction`, and that only the harness's session span carries `gen_ai.usage.*` because Claude Code sets none; Langfuse's handling of Claude Code's own token attributes is marked Unverified.
- SF3: applied. §8 has separate rows for Claude Code's spans under a local watcher and in a remote job (collector inside the job with a file exporter, or a push with the header held as a CI secret).
- SF4: applied. §8 side-by-side table folded into the shapes table; prices cut to one line each; §5 cut to its facts plus the OTLP behaviour MF1 needs; `## What transfers` rows 1–3 removed; sources list one line per product; badge count dropped. Length about 4,350 words without the Review response.
- NtH1: applied (verbatim "need to be present on each span in the trace, not only on the root span").
- NtH2: applied (two separate quoted sentences in source order).
- NtH3: applied (the table now uses registry span types throughout, with line citations).
- NtH4: applied, with a correction: the configuration page's ports table describes `/v1/traces` on 6006 as accepting "OTLP format (Protobuf)", so §3 says so and marks a JSON push Unverified.
- NtH5: applied (v2.1.268 floor for `parent.source`; the file sentence now concerns spans only, naming the raw-API-body file mode).
- NtH6: applied. §10 has a separate "When a standalone repository pays" paragraph with its own threshold (an outside user, or a release rhythm that parts from DevScene's).
- Framing updates (scenes never use one another; generic support allowed): applied. §0, §10 and `## What transfers` now say TraceScene is fed its own run model or OTLP through a generic ingestion interface, that the mapping from GraphScene's events lives on the DevScene side, and that a "second user" means an outside harness or application, never GraphScene itself. `_brief.md` citations were renumbered to the current lines (24, 27, 29).
