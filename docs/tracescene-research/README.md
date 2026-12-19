# TraceScene research — synthesis

**Who reads this:** the maintainer settling #621, and the planning sessions of the follow-up branches in §7. **It owns:** the merged answer of five forks to #621's five questions; the resolution of every conflict between the revised forks; the package map with each package's scope and dependencies; one ordered list of follow-up branches; where the trace lives and Studio as its viewer (§4.2, added after the round); one list of open questions. **It does not own:** the evidence. Every finding is cited to the fork section that holds it (`04 → §2.1`), and its sources are cited there. Nothing was re-researched, except the code checks named below.

## How this was researched

**Date and route.** One round on **2026-12-15**, on branch `chore_tracescene_research`, cut from `dev` at `b0917748`, under a brief ([`_brief.md`](_brief.md)) and a review brief ([`_review_brief.md`](_review_brief.md)). Five forks ran in parallel. Forks 01, 02, 04 and 05 started from this repository; fork 03 started from other products and standards and did not read the others. Each fork was reviewed once and revised by its author, who checked every finding against source before applying it. **No fork had a second review.**

**Framing changed three times mid-round** (maintainer, 2026-12-15; all in `_brief.md` → `## Framing`):
1. **Hosting is not ruled out.** Three deployment shapes are weighed: (a) local and file-backed; (b) self-hosted by the adopter; (c) hosted by the maintainer, its risk stated.
2. **The scenes never use one another.** `tracescene`, `graphscene`, `ragscene` and later scenes never import, depend on or read another's formats. Only DevScene's hosts and bridges use them, and any mapping between scenes lives on the DevScene side.
3. **A scene may offer generic support** another scene's integration uses — a listener, a callback, a sink protocol, an ingestion interface — if any adopter would use it too and it names no other scene.

Forks still running took each change into their revision; fork 02, already final, was amended for change 2.

| Fork | Review (MF / SF / NtH) | Review checks | Final state (from its Review response) |
|---|---|---|---|
| [`01-reporting-as-built.md`](01-reporting-as-built.md) | [FAIL](reviews/01-reporting-as-built.md) (2 / 6 / 3) | 64 citations, 0 fetches, 14 searches, 9 hard cases | All applied, NtH3 in part. Records stated per engine and route |
| [`02-graphscene-emission.md`](02-graphscene-emission.md) | [PASS](reviews/02-graphscene-emission.md) (0 / 5 / 5) | 38 citations, 6 fetches, 5 searches, 9 hard cases | All applied; NtH5 later superseded by framing change 2 (adapter home moved to the bridge). Correlation needs no API change |
| [`03-trace-products.md`](03-trace-products.md) | [FAIL](reviews/03-trace-products.md) (1 / 4 / 6) | 6 citations (all it has), 13 fetches, 16 source reads, 9 hard cases | All applied. Span identity minted at launch added (§9) |
| [`04-packages-and-bridge.md`](04-packages-and-bridge.md) | [FAIL](reviews/04-packages-and-bridge.md) (2 / 6 / 3) | 41 citations, 4 fetches, 14 searches, 9 hard cases | All applied. **Verdict moved:** the summary goes to a reporting package, not the bridge |
| [`05-branch-record.md`](05-branch-record.md) | [FAIL](reviews/05-branch-record.md) (3 / 6 / 3) | 41 citations, 1 fetch, 12 searches, 9 hard cases | All applied, SF6 (length) in part. `D` row reordered; cancelled-job case Documented |
| This synthesis, first draft | [FAIL](reviews/README.md) (5 / 9 / 7) | 36 fork citations, 12 code literals, 10 hard cases | See `## Review response` |

**Code checks for this synthesis** (2026-12-15, read only): `harness-runs/autonomous_logs/*` is ignored (`.gitignore:44`); the `run-reports` artifact kind stages only `run_summaries/<branch>_reports.json` (`scripts/lib/unit-commit-lib.sh:649-651`); the stall watchdog resets the run copy with `read-tree --reset -u` to the branch tip (`scripts/lib/harness-run-lib.sh:4636`, called at `scripts/autonomous-watcher.sh:5472`).

**Limits of the method.**
- **Read, never run.** Every design is unbuilt; the hard cases were walked on paper.
- **The revisions ran in parallel**, so a fork can cite another's pre-revision state. §6 names and resolves each conflict.
- **No second review**, so the revisions are unchecked. Every fork but 01 stays over the 4 000-word target (02: 4 395; 03: 4 905; 04: 4 555; 05: 4 638, review responses included).

**Three kinds of statement**, as in `docs/paid-team-layer-research.md`. **Documented**: a fork cites a source, and its label carries over with the citation. **Inference**: this synthesis's own conclusion, and every recommendation, resolution and branch here. **Unverified**: as a fork marked it. A sentence ending in a fork citation takes that fork's label; a claim a fork marked Inference is labelled so here.

---

## 1. The answer in brief

All five answers are recommendations, so **Inference**, built on the Documented facts cited in §2–§5.

| #621 question | Answer |
|---|---|
| **1. What TraceScene is** | A small neutral library: a host-agnostic **run model** (run, walk, node attempt, agent session, evaluation, cost), a **span-identity scheme**, one **mapping to OpenTelemetry GenAI spans**, and **writers** — an OTLP JSON file always, an OTLP push when an endpoint is set. It stores **files**, not a database, and builds **no viewer**: existing viewers cover the local and self-hosted shapes. A package in this repository first; its own repository once something outside DevScene uses it. |
| **2. How data reaches it** | **Fed by a host**, through its own generic ingestion interface. It reads no one's records. For DevScene, the bridge reads DevScene's committed run records and feeds it. GraphScene gains one generic run observer; DevScene's hosts timestamp the events and mint the ids. |
| **3. The bridge** | `devscene-tracescene`, built only when TraceScene is. It holds the trace feed: the reader of DevScene's records, the GraphScene-events → TraceScene mapping, redaction and the destination, plus the live send of parent spans when a live destination is set. It commits nothing. The run summary and run analytics do **not** go in it. |
| **4. The branch record** | The flow host's run driver commits the summary and the run reports, the summary with its `D` tick in one commit; the watcher keeps the run analytics commit and gains the run's trace record. Logs stay off the branch. |
| **5. The writer's home** | A **DevScene reporting package**, `devscene-run-report` — finding 4's route 1 — importing only `devscene_flow_host.records`. It moves first, before #504's *Done summary on the driver*, so the `D` row is built once. |

---

## 2. What TraceScene is (question 1)

**What the field shows.** Every trace product checked is *fed spans*, and none reads an application's own records (`03 → §7`). Every one takes OTLP; Langfuse Cloud stopped accepting its legacy trace API on 2026-11-16, while its score API stays (`03 → §2`). The field keeps conventions and span producers (OpenInference, OpenLLMetry, the OTel SDKs) apart from stores and viewers (Phoenix, Langfuse, desktop viewers) (`03 → §10`). The OpenTelemetry GenAI conventions are **"Status: Development"**, moved to `open-telemetry/semantic-conventions-genai`, whose v0.1.0 (2026-11-21) broke many names (`03 → §1`).

**What TraceScene holds** (`03 → §10`; `04 → §3.1`):
- A run model: run, graph walk and nested sub-walks, node attempt, agent session, evaluation (a verdict), cost and tokens, each with its ids.
- The span-identity scheme of §2.1: W3C random 16-byte trace ids and 8-byte span ids (`03 → §9`), so the minters — the watcher in shell, the flow host in Python — need no shared code, and TraceScene only validates the ids it is given (Inference).
- One mapping, every convention name in one place: a walk to `invoke_workflow`, a session to `gen_ai.client.invoke_agent`, a verdict to `gen_ai.evaluation.result`. The session choice is Inference (`03 → §9`). Only the harness's session span carries `gen_ai.usage.*`, because Claude Code sets none, so tokens are counted once (`03 → §9`).
- Writers: an OTLP JSON file, standard library only; an OTLP/HTTP push as an optional extra, since Phoenix's documented HTTP endpoint names protobuf only and a JSON push to it is Unverified (`03 → §3`; `04 → §3.1`, "export libraries as optional extras").
- A CLI turning a directory of run-model records into OTLP JSON, so it is usable with no host at all (`03 → §10`).

**What it does not hold**: a trace database, a viewer, or a receiver a run must keep alive. For shapes (a) and (b) each duplicates Phoenix, Langfuse OSS, `otel-desktop-viewer` or a collector (`03 → §10`, Inference). Its "local store" is the OTLP JSON file (§6 C7). Own views pay only under (c), or if DevScene's views (a finding traced to its fixing commit, cost per phase) fail to render in existing viewers — a test on real exported runs.

### 2.1 Span identity

Fork 03's review made this a requirement (`03 → §9`; review 03 MF1). Spans derived after the fact and Claude Code's live child spans join only if the parent ids exist **before** each session starts, since `claude -p` reads an inbound `TRACEPARENT` (`03 → §6`). So the ids are minted at launch and kept with the run's committed records; one trace id covers the whole run across sessions, parks and a continued remote job; and fixed ids make a re-export replace rather than duplicate (Unverified for Langfuse's and Phoenix's upsert; safe for the file).

**Late parents.** LangSmith drops a span whose parent never arrives, returns `200`, and buffers 12 hours by default; Langfuse "requires that a root span is sent" (`03 → §9`). So when Claude Code exports its own spans live to a (b) or (c) endpoint, the parent spans must be sent live too: at launch with a start time, and again at close — which works only if the backend upserts by id (Unverified, open question 7). Under (a) the file is written once and the risk does not arise.

**Who mints** (Inference; this synthesis, review MF4): GraphScene stays clockless and id-free (`02 → §4.3`), so DevScene's launchers mint.
- **The watcher mints the run's trace id**, because the watcher launches every run — task with or without the driver, user-review, docs (`01 → §1.0`). It mints once per branch run, before the first launch, and commits it as the run's trace record (§4). A later launch, or a new remote job, reads the committed id.
- **The watcher mints a span id per launch** and passes it as `TRACEPARENT` to the engine session or the run driver.
- **The run driver mints a span id per node attempt** under its launch span, and passes it to each node session.

### 2.2 Deployment shapes

| Shape | What runs | What DevScene builds |
|---|---|---|
| (a) Local, file-backed | an OTLP JSON file per run, opened in `otel-desktop-viewer` or `otel-tui` | run model, mapping, file writer, id minting |
| (b) Self-hosted by the adopter | Phoenix (one container, SQLite or PostgreSQL) or Langfuse OSS (Postgres, ClickHouse, Redis, S3; at least 4 cores / 16 GiB on a test VM) | (a), plus an OTLP push with the endpoint in config and its header from the environment or a CI secret, plus the live parent send of §2.1 |
| (c) Hosted by the maintainer | a multi-tenant service | a service: ingestion, auth, tenancy, store, views, retention, with the obligations `docs/paid-team-layer-research.md:32` names |

Source: `03 → §8`; `04 → §4.2`. (a) and (b) need the same output from DevScene, so **(a) closes off neither (b) nor (c)** while the output is OTLP with stable ids (`03 → §8`). What keeps (b) and (c) open (`04 → §4.2`): the bridge writes only through TraceScene's writer interface; the wire is OTLP; any server is its own distribution; redaction precedes every destination; the endpoint is in config and the key in the environment. **No TraceScene server is proposed for (b)** (§6 C6). **Remote jobs** have no receiver for Claude Code's spans: a collector started inside the job with a file exporter, or a push to the adopter's endpoint with the header held as a CI secret (`03 → §8`).

### 2.3 A package now, a repository later

Fork 03 finds an exporter inside the harness, free of DevScene imports, enough until a second user (`03 → §10`); fork 04 proposes `tracescene/` at the root beside `graphscene/`, with its own boundary test from its first commit (`04 → §8`). These agree (Inference): such a package *is* that module, and the framing makes it a package. **A standalone repository pays** once any holds (`03 → §10`; `04 → §8`; Inference): something outside DevScene uses it — the intended skills project, Studio, another harness; a use without DevScene works from a clean machine (`04 → §8`); its release rhythm parts from DevScene's, for example to follow a GenAI release; its shapes stop moving with DevScene's branches; or shape (c) is committed to. No scene depends on another, so its extraction does not wait on GraphScene's (`04 → §8`).

---

## 3. How data reaches it (question 2)

**The maintainer's expectation holds** (Inference on Documented ground): TraceScene is fed by a host and records what it is given. Every product checked is fed (`03 → §7`), and GraphScene's only file is the walk state, a position with no history (`02 → §1`), so there is nothing for TraceScene to read.

**What GraphScene hands a host today** (`02 → §1`, `§2`): per-attempt rows (`Launch`, `CallRun`), the passages each step carries, and the run exit — enough for a coarse per-session trace with cost. Set passes, retries, a set's passages and the outcome-to-step decisions show only through graph-declared hooks, which the flow host does not pass.

**What GraphScene adds** (`02 → §4`): one optional, generic `RunObserver` passed as `observer=`, with eight frozen events, `RunEnded` in a `finally`, and `fan_out` so one run feeds several observers. It reads no clock and creates no ids. About 170 lines of code and 300–400 of tests, no schema change (Inference). It is generic support under framing change 3. **Executor correlation needs no API change** (`02 → §4.4`): the host's `DispatchCounter.increment` runs in the parent task just before `create_task`, and Python copies the context into the new task (Documented, Python asyncio docs), so a context variable carries the `seq` into `Executor.run`; GraphScene states and tests that ordering. Attempt numbers restart per run-mode call, and the flow host's dispatch counter resets per drive in all five drivers, so attempt identity is scoped to one call (`02 → §1`, `§4.6`).

**The path, end to end** (Inference; `04 → §4.1`, `02 → §4.6`, §2.1):
1. The flow host composes, with `fan_out`, a durable event writer beside `NodeSessions`, appending GraphScene's events with the node span ids it minted. Writing what GraphScene and the launches report is collection, so it stays in the flow host (§6 C2).
2. Engine sessions are not walked by GraphScene; the bridge takes them from `run-analytics.json`, which the watcher commits after every session (`04 → §4.1`), joined to the launch span ids in the run's trace record.
3. The records are committed (§4). The bridge reads the committed files idempotently, keyed by stable ids, maps them to TraceScene's run model, redacts, and writes through TraceScene. It runs at drive end, at the next drive's start, and from the watcher after any session, so a killed drive or a continued job still exports (`04 → §4.1`).
4. TraceScene writes OTLP and never sees a GraphScene or DevScene shape.

An adopter with TraceScene and no DevScene feeds its run model through the same interface or uses its CLI. A GraphScene adopter without DevScene uses the observer in its own host and writes its own mapping (`04 → ## Proposed answer` item 4).

---

## 4. The package map and the branch record (questions 3, 4, 5)

| Package | Holds | May depend on | Never |
|---|---|---|---|
| `graphscene` | the engine, plus the generic `RunObserver`, `fan_out`, and the stated launch-ordering contract | the standard library and its declared deps | any other scene; any DevScene meaning |
| `tracescene` | run model, span ids, GenAI mapping, OTLP file writer, a CLI; the OTLP push as an optional extra | the standard library; export libraries as optional extras | any other scene; any DevScene format; a server's dependencies |
| `devscene-flow-host` | the graph host and executor, as today; **collection**: `ClaudeExecutor`, `UsageSink`, `NodeSessions`, `record_report` and the run reports record, the `report` verb under its own console script, the durable event writer and node span ids; the commits of its own rows, the `D` row included | `graphscene`'s public surface | `tracescene`; importing the reporting package or the bridge |
| `devscene-run-report` (new) | the run summary's `write` verb, renderer, templates and summary-only readers, for every engine; later the `run-analytics.sh` port | `devscene_flow_host.records` only | the flow host's `host` / `commands`; `graphscene`; `tracescene` |
| `devscene-tracescene` (new, with TraceScene) | the trace feed: the reader of DevScene's committed run records, the mapping to TraceScene's run model, redaction, destination, live parent sends | `tracescene`, `devscene_flow_host.records` | committing anything |
| RagScene's bridge, if needed | named only: RagScene's configuration for DevScene's corpus and the `search_docs` wiring (`04 → §7`) | possibly no Python package at all (`04 → §7`) | — |

Sources: `04 → §3`, `§2.1`, `§2.2`, `§4.1`; `01 → ## Proposed answer`; `02 → ## Proposed answer` item 5; `05 → ## Proposed answer`. The flow host calls the reporting package and the bridge as processes, never as imports (`04 → ## Dependencies on other forks`).

**`devscene-flow-host`'s resulting scope.** The graph host and executor, plus collection: it records what its launches and agents report and commits the run's records at its own rows. It renders no run summary and no trace. The observations, clarification-digest and statistics rows, which do render, stay for now: they are function nodes in phase rows, and moving them moves graph steps, not a command (`01 → ## Proposed answer` item 6; open question 2). Its README scope sentence returns to the rule documents' wording plus "records what its launches and agents report" (`04 → ## Proposed answer` item 3).

**GraphScene's resulting scope.** Unchanged in kind — provider-neutral and flow-neutral — plus one generic observer and one stated ordering contract.

**The cut.** `write` reaches only the flow host's `records` and three helpers: `atomic_file` and `machine_paths` move down into `records`, both standard-library only, and the two-line `one_line` is copied (`04 → §3.2`). `report` imports `host/run_reports.py` → `commit_points` → `run_control` → `graphscene` (`host/run_control.py:48`), so it stays in the flow host under its own console script; `run-summary.sh` picks the script by its first argument, so the plugin's `run-summary.sh write` and `run-summary.sh report` literals do not change (`04 → §2.2`).

**What a new shipped package costs** (`04 → §5`). The shipping path is written for exactly two packages: `hr_flow_host_exec`'s `PYTHONPATH`, the shell mirror checks (`flow-walker.sh:224` among them), `generators/flowHostPackages.ts`, `cli/src/flowHost/layout.ts`, and a single synced project whose `--project` value both `uv sync` and `hr_flow_host_exec` use. The first branch turns them into lists and settles the environment; a stale lock under `--frozen` would stop every run.

### 4.1 The branch record

**Today** (`05 → §1`; `01 → §1.0`, `§1.3`). The engine session commits the run summary after a separate `D` tick, so a crash between them leaves a `completed` run with no summary and nothing retries it (`05 → §2`). The run reports record is committed at every drive end; run analytics by the watcher after every launch, except a launch ended by a stall kill or refused push (skipped) or the job step's `timeout-minutes` (lost) (`01 → §1.3`). Logs never reach the branch; on a remote job the branch is the only durable home, and node streams, `node-sessions.jsonl` and `observations.json` (`01 → §1.1`) and `test_run_logs/` (`01 → §1.3`) are lost with the runner. Only `run-analytics.json` reaches the branch for every engine and route; user-review runs leave no summary and no reports record, docs runs only their checklist and analytics (`01 → §1.0`).

**After the move** (`05 → ## Proposed answer`; trace rows Inference, this synthesis):

| Record | Written by | Committed by | When, and under what kind |
|---|---|---|---|
| Run summary, task | `devscene-run-report write` | flow host, `D` row | `check_complete` → `commit_reports` → `write_summary` → `commit_summary` (`--artifact run-summary --flip D --push`, `atomicWithPredecessor`) → `tick_done`; `not_committed → tick_done` |
| Run summary, user-review / docs | `devscene-run-report write` | flow host | the round's last `R5` row / the docs graph's end (§7 branches 6, 7) |
| Run reports record | flow host | flow host | end of each B and C2 row, and drive end (`run-reports`) |
| Run trace record: the trace id, each launch's span id | watcher | watcher | the trace id before the first launch, a launch's span id with that launch's analytics commit; a new artifact kind under `<stateDir>/run_traces/<branch>/` |
| Run event file: GraphScene events and node span ids | flow host | flow host | with the run reports record, under its own artifact kind in `<stateDir>/run_traces/<branch>/` — never under `autonomous_logs/`, which is ignored |
| Run analytics | `run-analytics.sh` (later the reporting package's port) | watcher | after every launch |
| Trace export | the bridge, from committed records | nothing | after the fact; a live parent send when (b) or (c) is set; never changes a run's status |
| Logs | watcher, driver, gate worker | never | — |

**The rule** (`05 → §3.1`): the party that owns the walk commits; the reporting package and the bridge commit nothing. The event file follows the reports record's discipline: it is kept out of unit commits by naming it under its own kind, and on a refused commit it is put back as the reports record is (Inference; branch 12 settles the mechanism).

**Hard cases** (`05 → §1.6`, `§3.2`; Inference for the trace rows):
- **Park, pause, budget stop.** The summary is written only on completion; a re-drive retries; a second write reports `unchanged`. A PAUSE cannot fall between write and commit, because `commit_summary` is `atomicWithPredecessor`. The trace id is already committed, so the next launch reads it.
- **Refused summary commit.** `D` is still ticked, so it is not handed off twice.
- **Session killed mid-node, stall reset.** The watchdog resets the run copy to the branch tip, wiping uncommitted tracked changes (code check above; `01 → §1.3`, which fork 05 understated — §6 C8). The reports record and the event file lose everything since their last commit; committing both per row bounds the loss to one row. The bridge closes attempts left open as abandoned (`02 → §4.6`).
- **Cancelled job, or job step timed out.** The runner kills the process tree before the driver's `finally` can be relied on (Documented: `devscene-run.yml:1035-1037` and GitHub's cancellation docs, `05 → §1.5`). An ordinary time-limit stop is a clean `budget` stop, where `finally` runs. A continuing job reads the committed trace id, so the trace stays one.
- **Refused push.** Locally the push-refusal pass fails the run and records no analytics for that launch; on a job, `Push the branch` retries (`05 → §1.6`).
- **Every engine.** The watcher mints and commits the trace record for user-review and docs runs and for task runs with the driver off, so they keep one trace; they have no event file, and their trace is launch and session spans only.

### 4.2 Where the trace lives, and Studio as its viewer

Added after the round, from the maintainer's discussion of 2026-12-15. **Inference** throughout unless a source is cited.

**The harness never reads its own trace,** so where the trace lives matters only to its readers. On a remote job, anything not committed is lost with the runner (`01 → §1.1`, `§1.3`), so a reader of remote runs needs the file committed and pushed. GitHub's job artifacts are the other carrier, but they expire and need the API to fetch (**Unverified**: retention defaults not checked here).

| Location | For | Against |
|---|---|---|
| **The run's branch, `<stateDir>/run_traces/<branch>/`** (§4.1) | Same pattern as `run_analytics/` (`01 → §1.3`); works for local and remote runs; whoever clones has it | Merges into the default branch with the run and accumulates, as `run_analytics/` already does |
| A separate ref (an orphan traces branch) | The default branch stays clean; a reader fetches one ref | A second push target for every run: wrapper and push-guard changes, and its own clean-up |
| Machine-local only | No repository growth | Lost for remote runs; a reader sees only that machine's runs |

**Recommendation:** the run's branch, as §4.1 has it, with a compact file. Move to a separate ref only if a real run shows the size hurting (open question 4).

**Studio as the viewer.** DevScene Studio reads none of the run records today (`01 → ## Open questions` 3, checked at Studio `7a4b15b`). Reading the committed trace, the run analytics and the run summary from the repository would make it a local, free viewer of DevScene runs:
- **Traces travel with the code.** Each run's trace is versioned beside the commits it produced, with no server, account or hosted store. Hosted and self-hosted products keep traces in their own store.
- **DevScene-aware views** that generic viewers may not draw: a review finding traced to its unit, sessions, gate round and fixing commit, and cost and quality by phase — the B1 and B3 experiences of `docs/scene-integration-layer-research/06-suite-as-built.md` → `### 3.1 What only the bridge gives`. Whether existing viewers render them is fork 03's open test (`03 → §10`).
- **No lock-in.** The file is OTLP (§2), so the same trace still opens in `otel-desktop-viewer` or an adopter's Phoenix or Langfuse.

**Its limits, stated plainly.** One repository at a time: no cross-repository or team rollup, which is B5 and sat in the paid team layer (`06-suite-as-built.md` → `### 3.1 What only the bridge gives`). DevScene runs only: no search across arbitrary applications' spans, no eval workflows, no prompt management. So the claim that holds is "a free, local viewer for DevScene runs", not "an alternative to Langfuse or Phoenix".

**No content by default.** A committed trace sits in git history for good: public on a public repository, removable only by rewriting history, and a leaked key stays in every clone. So the committed file carries ids, agent and node names, times, tokens, costs and verdicts, which are enough for Studio's views; prompt and output text are opt-in and never committed, kept machine-local or sent only to a self-hosted endpoint. Machine paths are scrubbed as the summary writer scrubs them (`04 → §4.2`). This fixes branch 12's file and branch 13's writer to a no-content default.

---

## 5. Why not the bridge

The summary and a trace feed share only the ledger and the run reports record, which each reads through the flow host's `records` anyway. Putting the summary in the bridge would tie every run's summary to `tracescene` — after extraction, to an external release — to save one package, and would need the bridge before TraceScene exists (`04 → §2.1`; review 04 MF2, SF3). TraceScene itself cannot hold it: the summary renders DevScene's ledger entries, review indexes and `**Assumption:**` lines (`04 → §2.1`).

---

## 6. Conflicts between the forks, and their resolution

All resolutions are **Inference** (this synthesis).

**C1. Where the summary writer goes.** Fork 05 assumed the bridge (`05 → ## Follow-up branches` 1); fork 01 left it to fork 04 (`01 → ## Proposed answer` item 3); fork 04 moved from the bridge to a reporting package after review (`04 → §2.1`). **Resolution: the reporting package**, on fork 04's corrected facts (§5). Fork 05's design is unaffected: its "bridge (`write`)" cells read "reporting package".

**C2. Who owns GraphScene's observer.** Fork 02 assumed the bridge (`02 → ## Dependencies on other forks`); fork 04 splits it, the flow host owning the durable writer and the bridge reading the file (`04 → §4.1`). **Resolution: fork 04's split.** Writing what GraphScene and launches report is collection, which the framing keeps in the flow host, and the flow host then never loads the bridge. The mapping stays in the bridge, as both forks now agree.

**C3. Where run analytics and its port go.** Fork 01 put the reader and the port in the bridge (`01 → ## Proposed answer` item 5); fork 04 puts the port in the reporting package (`04 → §6`). **Resolution: both, for different things.** The record and its port are a DevScene report every run needs, so they go to the reporting package; the bridge only reads `run-analytics.json` to build spans. Fork 01's concern — no DevScene format in TraceScene — holds either way.

**C4. Is the event file committed, and where does it live?** Forks 02 and 04 need it committed for a continued job to re-derive (`02 → ## Dependencies on other forks`; `04 → §4.1`), but fork 04 places it under the run's log directory, which is ignored (`.gitignore:44`); fork 05 says the trace feed commits nothing and logs stay off the branch (`05 → §3.5`, `§3.6`). **Resolution:** the event file is a run record, not a log. It lives under `<stateDir>/run_traces/<branch>/`, the flow host commits it at the run reports record's points under its own artifact kind (the `run-reports` kind stages only `_reports.json`, `unit-commit-lib.sh:649-651`), and the bridge still commits nothing. Its size is open question 4.

**C5. Span ids versus an id-free observer and after-the-fact derivation.** Fork 03 requires ids minted at launch and parents sent in time (`03 → §9`); fork 02's observer creates no ids (`02 → §4.3`); forks 04 and 05 derive the trace after the fact (`04 → §4.1`; `05 → §3.5`). **Resolution:** GraphScene stays id-free; the watcher and the run driver mint at launch and commit the ids (§2.1, §4.1); the bridge derives later, reusing them. Only when Claude Code exports live to (b) or (c) does the bridge also send parent spans live, called by the watcher and the driver as a process at launch and close (§7 branch 15).

**C6. A TraceScene server.** Fork 04 lists `tracescene-server` and `feat_tracescene_server` for shape (b) (`04 → §3.1`, `## Follow-up branches` 9); fork 03 finds a server for (b) duplicates Phoenix and Langfuse (`03 → §8`). **Resolution: no server branch.** (b) is an OTLP destination; a server exists only under (c), which is the maintainer's call.

**C7. A store and views in TraceScene.** Fork 04 gives `tracescene` "a local store" and "views" (`04 → §3.1`, `## Follow-up branches` 4); fork 03 finds neither should be built (`03 → §10`). **Resolution:** TraceScene's local store is the OTLP JSON file, and it has no views; fork 04 deferred both to fork 03 ("as fork 03 settles them", `04 → §3.1`).

**C8. What a stall kill does to uncommitted records.** Fork 01 says a stall reset wipes a reports record changed but not yet committed (`01 → §1.3`); fork 05's endings table does not count that loss (`05 → §1.6`). **Resolution: fork 01 is right** (code check above). Per-row commits of the reports record and the event file (§7 branches 3 and 12) bound the loss.

---

## 7. Follow-up branches, in order

Two tracks. The **reporting track** is what #621 requires before more reporting is built. The **trace track** starts with three generic or local improvements that pay on their own; branches 12–15 wait, as fork 06 of the scene-integration research advises for work that serves no current user, until a team or adopter asks for traces (`docs/scene-integration-layer-research/06-suite-as-built.md` → §6.4).

**Reporting track**
1. **`refactor_run_summary_package`** — Move the summary's `write` route, template, readers and suites into a new `devscene-run-report/`, with the two helpers moved into `records`, `one_line` copied, the console scripts split by verb and the shipped layout made a list. Waits on this research. (`04` 1; `01` 1–2; `05` 1)
2. **`chore_flow_host_scope_restatement`** — Hand-edit `devscene-flow-host/README.md` and both conventions documents to the post-move scope and the scene rule, leaving the new package's conventions document to a supervised `/devscene:analyze` pass by the maintainer. Waits on 1. (`04` 2)
3. **`feat_run_reports_row_commit`** — Commit the run reports record at the end of each B and C2 row as well as at drive end. Waits on nothing. (`05` 3)
4. **`feat_done_summary_driver`** — Build #504's *Done summary on the driver* as the `task_done` row of §4.1, with `next: done`, the `completed` notification naming the file and the `Observations._put_back_committed` fix. Waits on 1. (`05` 2; `01` 3)
5. **`feat_run_summary_status`** — Make `/devscene:branch-status` read the summary's owed sections and the remote completion comment carry or link the file. Waits on 4. (`05` 4)
6. **`feat_user_review_phase_d_driver`** — Build #504's *Phase D (`R5`)* with the user-review summary section in the reporting package, one section per round. Waits on 4. (`05` 5; `04` 3)
7. **`feat_docs_catalog_driver`** — Build #504's *Docs catalog run*, ending with the docs summary section. Waits on 4. (`05` 6; `04` 3)
8. **`refactor_run_analytics_port`** — Port `run-analytics.sh` into the reporting package with schema 4 and the watcher's call unchanged. Waits on 1. (`04` 6; `01` 5)

**Trace track**
9. **`chore_graphscene_launch_ordering_contract`** — State and test in `engine/set_execution.py` that `DispatchCounter.increment` runs in the parent task just before the task running `Executor.run` is created. Waits on nothing. (`02` 1)
10. **`refactor_flow_host_usage_pairing`** — Replace `NodeSessions`' node-and-result pairing with the `seq` carried in a context variable. Waits on 9. (`02` 2)
11. **`feat_graphscene_run_observer`** — Add `RunObserver`, its eight events, `pass_index` and `fan_out` to GraphScene's run mode. Waits on nothing. (`02` 3)
12. **`feat_run_trace_record`** — Mint and commit the run's trace id and launch span ids in the watcher, and the node span ids and durable event file in the flow host, under `<stateDir>/run_traces/<branch>/` with their own artifact kinds and no prompt or output content (§4.2). Waits on 3, 10, 11, and on a user asking. (§2.1, §4.1; `04 → §4.1`; `03 → §9`; `01` 4)
13. **`feat_tracescene_core`** — Create `tracescene/` with its run model, ids, GenAI mapping, OTLP JSON file writer, CLI and a boundary test naming every other scene. Waits on 1, and on a user asking. (`04` 4; `03 → §10`)
14. **`feat_devscene_trace_feed`** — Create `devscene-tracescene`, reading the committed run records idempotently and writing through TraceScene to a file. Waits on 12, 13. (`04` 5; `05` 7)
15. **`feat_tracescene_otlp_destination`** — Add the OTLP push as an optional extra, its config and secret, redaction, and the live parent sends of §2.1. Waits on 14, and on the maintainer choosing (b) or (c). (`04` 7; `03 → §9`)
16. **`chore_tracescene_extraction`** — Move `tracescene/` to its own repository once one of §2.3's conditions holds. Waits on 13. (`04` 8)
17. **`feat_studio_run_traces`** (in the Studio repository) — Make Studio read a branch's committed trace, run analytics and run summary and show the run's walk, sessions, costs and verdicts. Waits on 12 for traces; can start on run analytics and the summary at once. (§4.2)

---

## 8. Open questions

1. **The reporting package's name:** _decided by the maintainer, 2026-12-15:_ `devscene-run-report`. Still open: the flow host's console-script name for `report` (`04 → ## Open questions` 1).
2. **Do observations, the digest and statistics leave the flow host later?** They render but run as graph steps (`01 → ## Open questions` 1).
3. **The environment**: a uv workspace, the top package's project, or two environments (`04 → §5`). A clean adopter provision settles it.
4. **The event file's size on the branch** over a long run (§6 C4). A real run with branch 12 shows it; if too large, commit a compacted form.
5. **Does the summary carry the run's cost and wall time?** It would need a watcher-written section, since analytics are recorded after the launch (`05 → ## Open questions`).
6. **Should the run reports record become per run** before the user-review section is built (`05 → ## Open questions`)?
7. **Backend behaviour**: do Langfuse and Phoenix accept late parents and upsert a re-sent span id? Does Langfuse turn a `gen_ai.evaluation.result` event into a score? Does Phoenix take OTLP JSON? A test against each settles it (`03 → ## Open questions`).
8. **Do adopters want Claude Code's own spans** enough to run a receiver during a run, or a collector inside a remote job (`03 → ## Open questions`)? Without one, the trace stops at the session span and the live parent send is unneeded.
9. **Which deployment shape to support first, and the default redaction** for a trace leaving the machine (`04 → ## Open questions` 4). Phoenix is the lighter self-hosted target; Langfuse OSS has scores and sessions (`03 → ## Open questions`).
10. **Is a stated ordering contract the long-term correlation**, or should `seq` and attempt join `Executor.run`'s arguments at the next breaking GraphScene release (`02 → ## Open questions` 1)?
11. **Real-run checks owed**: a drive killed between `write_summary` and `commit_summary`, then re-driven; the first `next: done` launch; a summary commit whose push is refused (`05 → ## Open questions`); a killed or timed-out remote job's lost sessions (`01 → ## Open questions` 2).

---

## Review response

One line per finding of [`reviews/README.md`](reviews/README.md). Each was checked against source before applying.

- **MF1** applied: two helpers move, `one_line` is copied (§4, branch 1).
- **MF2** applied: the event file lives under `<stateDir>/run_traces/<branch>/`, not the ignored log directory, under its own artifact kind, kept out of unit commits and put back on a refused commit (§4.1, C4; code checks in the method section).
- **MF3** applied: added as C8; the stall-reset loss is in §4.1's hard cases, bounded by per-row commits.
- **MF4** applied: the watcher mints and commits the run's trace id and launch span ids for every engine and route (§2.1, §4.1).
- **MF5** applied: the live parent send under (b) or (c) is in §2.1 and C5, and branch 15 builds it.
- **SF1** applied: the track header no longer claims independence; 12 waits on 3, 10, 11; 13 waits on 1.
- **SF2** applied: §4 says the flow host renders no summary or trace, and names the three rendering rows it keeps.
- **SF3** applied: the statement-kinds paragraph says how labels carry over; §1 is labelled Inference; recommendations are labelled throughout.
- **SF4** applied: fork 02's word count added; its NtH5 marked superseded.
- **SF5** applied: branch 12 joins the gated group, with the stop rule cited as written.
- **SF6** applied: the OTLP push is an optional extra; Phoenix's JSON acceptance is open question 7.
- **SF7** applied: branch 4 carries the `Observations._put_back_committed` fix.
- **SF8** applied: added as C7.
- **SF9** applied in part: §6 (trace path) folded into §3, "Today" collapsed, the old C7 (branch order) dropped, branch goals shortened, the "why not the bridge" paragraph kept once as §5 for C1 to cite. The file still grew, to about 5 700 words, because MF2–MF5 and C7–C8 added the trace record's design; not cut further.
- **NtH1** applied (§3: per-call attempts, per-drive counter). **NtH2** applied (§2.3). **NtH3** applied (§4.1 cites `01 → §1.1` and `§1.3`). **NtH4** applied in the rewrite of branches 1 and 4. **NtH5** applied. **NtH6** applied (§2). **NtH7** applied (`03 → §7`).
