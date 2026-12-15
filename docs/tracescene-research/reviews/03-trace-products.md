# Review — 03-trace-products.md
verdict: FAIL
Checks run 2026-12-15: 6 repository citations checked (every one the file has; it cites fewer than the 15 the review brief asks to sample) plus issue #621; 13 WebFetch fetches (langfuse.com compatibility, OTel integration, self-hosting, docker-compose, pricing; arize.com Phoenix configuration and architecture; code.claude.com monitoring-usage (both halves) and agent-sdk/observability; opentelemetry.io gen-ai moved notice; docs.langchain.com LangSmith self-hosted and trace-with-opentelemetry); 16 `gh api` source reads (semantic-conventions-genai releases, `CHANGELOG.md`, `docs/README.md`, `gen-ai-agent-spans.md`, `client-invoke-agent.md`, `gen-ai-events.md`, `execute-tool.md`; opentelemetry-specification `trace/api.md`, `protocol/file-exporter.md`; opentelemetry-proto README; collector-contrib fileexporter README; openinference `spec/README.md` and licence; openllmetry `semconv_ai/__init__.py`; langfuse LICENSE; phoenix LICENSE; otel-desktop-viewer and otel-tui READMEs and licences); 0 web searches; 9 hard cases walked.

## Must Fix

- **MF1. Two of the patterns in `## What transfers` conflict, and the file does not say how to fit them together.** One row says to derive spans after the fact from records (`trace/api.md:411-413, 675`). Another says to parent each `claude -p` session through `TRACEPARENT`. To use `TRACEPARENT`, the node span's trace id and span id have to exist *before* the session starts. Claude Code then pushes its child spans live, while the harness writes its own spans later. Three gaps follow from that:
  - **Ids minted at launch.** The ids have to be created at launch and kept in the harness's records, so that the later derivation reuses them. The file does not say this.
  - **One trace across sessions and jobs.** A run is spread over several sessions, or over a remote job ended at its time limit and continued by a new job from the pushed branch. The trace id has to be kept on the branch for all of them to share one trace. The file does not say this either.
  - **Child spans dropped by LangSmith.** LangSmith documents that "A span whose parent is never sent to LangSmith is dropped", with a 200 response and so with no error. The parent is buffered only for `REDIS_RUNS_EXPIRY_SECONDS`, 12 hours by default (https://docs.langchain.com/langsmith/trace-with-opentelemetry). A run that parks overnight and sends its parent spans only at the end loses Claude Code's child spans in shape (b) or (c) without any error.

  A second write of the same run's export also needs ids fixed at launch, so that it replaces the first rather than duplicating it.

  Change: add a "span identity" row to `## What transfers` and a paragraph to §10. Ids are minted when a node launches and kept in the run's records. The trace id lives for the whole run and is carried across sessions and remote jobs through the branch. Re-export is idempotent. Mark the orphan-drop behaviour as a known cost of pushing live child spans under parents that are derived later (Documented, LangSmith URL above). Add one open question: does Langfuse or Phoenix accept late parents, and for how long?

## Should Fix

- **SF1. "Langfuse removed its own API in its favour" (§8 pattern 1; similar wording in §2, "OTLP only") overstates the source.** The compatibility page keeps "Score ingestion through `/api/public/ingestion` and direct `/api/public/scores` ingestion" supported (https://langfuse.com/docs/compatibility). That matters here, because reviews and gates map to scores. The file never checks whether Langfuse turns a `gen_ai.evaluation.result` log event into a score. The OTel integration page documents the mapping for spans, not for log events. Change: say that traces and observations are OTLP-only, and that scores still have a native API. Mark "evaluation event → Langfuse score" **Unverified**, and add it to `## Open questions`.

- **SF2. "A session to `invoke_agent`" (§10, `## What transfers` row 5) does not say which span type.** `gen_ai.invoke_agent.internal` covers an invocation "executed within the instrumented process". "For agent invocations targeting an out-of-process or remote agent service", the spec points to `gen_ai.client.invoke_agent` (`genai:docs/gen-ai/gen-ai-agent-spans.md → ### Invoke agent internal span`, `client-invoke-agent.md`). A `claude -p` child process is out of process, and Claude Code adds its own `claude_code.interaction` span under it. The harness's session span and that interaction span then both describe the same session. Change: name the span type the session gets, and label the choice as **Inference**. Name the overlap with `claude_code.interaction`, and say which of the two carries the token counts. The file's own "count tokens once" row requires that.

- **SF3. The two launch routes are not covered.** In §9 and §10, "a receiver during the run" is weighed only for a local machine. A remote job (GitHub Actions) has no Phoenix or desktop viewer. There, Claude Code's own spans would need a collector running inside the job, or a push to the adopter's endpoint from the runner, with the endpoint's credentials as a secret. Change: add one line per route to §9's "Claude Code's own spans" row: local watcher, and remote job.

- **SF4. Length: about 5 400 words against a 2 000 – 4 000 target.** Concrete cuts, about 1 500 words in all:
  - Fold the §8 table into §9. Its "Ships as" and "Needs a running server" columns repeat §2–§7, and §9 repeats them again.
  - Cut §2's and §9's per-plan prices to one line: "vendor tiers from free to $2,499/month; DPA on all, SOC 2 / ISO 27001 on paid".
  - Cut §5 (LangSmith) to two sentences.
  - Cut `## What transfers` rows 1–3. They restate §9.
  - Shorten the sources list in the method section to one line per product. The URLs are cited inline already.
  - Drop the "62 Development badges, 11 Stable" count. A grep of the file gives 63 and 11, and the count adds nothing to "Development".

## Nice to Have

- **NtH1. §2 says "set 'on every span, not just the root span'", but that is not verbatim.** The page reads "they need to be present on each span in the trace, not only on the root span" (https://langfuse.com/integrations/native/opentelemetry). The method section says quotes are verbatim. Fix the quote.
- **NtH2. §3's OpenInference quote reverses the source's order.** "OpenInference adds no new signal or wire format … Every OpenInference trace is a valid OTLP trace" joins `spec/README.md` line 20 and line 16 under one ellipsis, in the wrong order. Quote them as two sentences.
- **NtH3. §1's table heading says "Span (registry type)", but the column mixes two kinds of name.** It holds operation names (`create_agent`, `plan`, `execute_tool`) and registry types (`gen_ai.client.invoke_agent`, `gen_ai.invoke_agent.internal`). The registry types are `gen_ai.create_agent.client` and `gen_ai.plan.internal` (`gen-ai-agent-spans.md:34, 592`). Use one kind of name throughout.
- **NtH4. §3 and §7 give only Phoenix's gRPC collector on 4317.** Phoenix also "accepts OTLP trace data at `/v1/traces`" over HTTP on 6006 (https://arize.com/docs/phoenix/self-hosting/configuration). That port is the one the file's own OTLP/HTTP-JSON push would use, so state it.
- **NtH5. §6 needs a version floor and a caveat on files.**
  - **Version floor.** The `parent.source` attribute "Requires Claude Code v2.1.268 or later" (monitoring-usage). Add that floor to the `TRACEPARENT` paragraph.
  - **"Cannot be written straight to a file".** Claude Code *can* write raw API bodies to files, through `OTEL_LOG_RAW_API_BODIES=file:<dir>`, together with `index.jsonl` (monitoring-usage). That does not cover spans. Qualify the sentence so it is about spans only.
- **NtH6. §10 "When the split pays" mixes up a separate package and a separate repository.** The brief asks *when* extracting a standalone repository pays off (`_brief.md:26`). §10 answers this only for a separate package. Say whether the same thresholds hold for the repository, or name what differs.

Verified as stated:
- **OpenTelemetry GenAI conventions.**
  - opentelemetry.io now shows a "moved" notice.
  - `semantic-conventions-genai` `docs/README.md` and `gen-ai-agent-spans.md` both have status Development.
  - `v0.1.0` was published 2026-11-21T00:29:01Z. It lists changes since v1.41.0 and depends on v1.45.0.
  - The breaking change that merges `invoke_workflow` into `gen_ai.invoke_agent.internal` holds as quoted, including that `gen_ai.operation.name` stays `invoke_workflow` and that `gen_ai.workflow.name` is replaced by `gen_ai.agent.name`.
  - The `OTEL_SEMCONV_STABILITY_OPT_IN` guidance is removed. This sits under v0.1.0's Clarifications.
  - The `StateGraph` example, the sentence on nested sub-graphs, the `gen_ai.conversation.id` wording and its condition, the span name format and the `INTERNAL` span kind all hold.
  - `gen_ai.evaluation.result` holds, with the `pass`/`fail` label examples and the warning that events are "in-development".
  - The "Don't sum `gen_ai.usage.*`" warning holds.
- **OpenTelemetry specification, proto and collector.**
  - `trace/api.md:411` and `:675` are correct.
  - OTLP JSON maturity is Stable in the opentelemetry-proto README.
  - The file exporter spec has status Development, is described as "a placeholder", and lists the *Reliability* use case.
  - The collector-contrib `fileexporter` is alpha for traces.
- **Langfuse.**
  - Legacy ingestion was cut off on Cloud on 2026-11-16, and is rejected in self-hosted v4 `events_only` mode.
  - `/api/public/otel` accepts HTTP/JSON and HTTP/protobuf, with no gRPC.
  - The `x-langfuse-ingestion-version: 4` header holds.
  - Session precedence holds ("the first listed wins"), and "A recognized `langfuse.observation.type` always wins" holds.
  - The self-host components, their roles and the Compose limits all hold: 4 cores, 16 GiB, 100 GiB, t3.xlarge, seven services, no HA or backup, Helm for production.
  - Pricing tiers, DPA on all plans, SOC 2 / ISO 27001 on Pro and Enterprise, and the SLA at Enterprise all hold.
  - The LICENSE is MIT outside `ee/`, © ClickHouse, Inc.
- **Phoenix and OpenInference.**
  - Phoenix defaults to SQLite in a temporary folder, with PostgreSQL as the alternative.
  - Ports 6006 and 4317 hold.
  - The SQLite / PostgreSQL suitability, horizontal scaling, "one tenant" and authentication methods all hold. The architecture page gives no sizing.
  - Phoenix is under ELv2. OpenInference is under Apache-2.0.
- **OpenLLMetry.** The `traceloop.span.kind` and `traceloop.workflow.name` constants are at lines 121–122, and the span-kind enum is at lines 381–386.
- **LangSmith.** Self-hosting is an Enterprise add-on. It uses ClickHouse, or SmithDB from 0.17, and blob storage is required from v0.18.
- **Claude Code and the Agent SDK.**
  - Inbound `TRACEPARENT` is read in `-p` and SDK sessions, and `parent.source` takes `env` or `none`.
  - Traces are beta and off by default, and need `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA`.
  - The span tree and the subagent nesting hold.
  - The quote "Claude Code doesn't set `gen_ai.usage.*` attributes" and the cache mapping hold.
  - The SDK has no telemetry of its own, should not use the `console` exporter, fails silently, and loses the buffer when killed. "Tracing is in beta. Span names and attributes may change" holds, and so does the SDK's automatic injection of `TRACEPARENT`.
- **Local viewers.**
  - otel-desktop-viewer uses DuckDB `current.duckdb` with a 2 GB cap, listens on 4317 and 4318, accepts a dragged OTLP JSON file, and has `query` and `skills` commands.
  - otel-tui has `--from-json-file`.
  - Both are Apache-2.0.
- **Repository.**
  - `ROADMAP.md:86`, `graphscene/README.md:7`, `docs/paid-team-layer-research.md:32` and `:185`, `docs/scene-integration-layer-research/01-graphscene-comparison.md:107` and `_brief.md:28` all quote as stated.
- **Settled framing.** The framing is respected: shapes (b) and (c) are kept open; there is no GraphScene emission and no DevScene-only TraceScene part; and the argument against "TraceScene records and saves" is evidence-based and labelled Inference.
