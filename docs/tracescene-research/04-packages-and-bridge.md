# TraceScene research — The package map

**Who reads this:** the maintainer settling #621's third and fifth questions, the synthesis writer, and the planners of the branches that move the run summary writer and build TraceScene. **It owns:** what `tracescene` holds and may depend on; what the DevScene–TraceScene bridge holds and may depend on, and its name; what stays in `devscene-flow-host`; GraphScene's resulting scope; the home of the run summary's rendering and writing, of every engine's section and of run analytics; how the packages are wired and shipped, and what a new package costs; RagScene's bridge, named only; when extracting TraceScene pays. **It does not own:** the inventory of run records (fork 01), GraphScene's emission (fork 02), trace products (fork 03), or when records are committed (fork 05).

## How this was researched

- **Date and route.** 2026-12-15, on branch `chore_tracescene_research` at `b0917748`, in `../devscene-chore_tracescene_research`. Issues #621, #494, #497 and #425 were read with `gh issue view`. Everything else was read from this branch with `grep`, `sed` and `git show`. Nothing was run. The revision also read forks 01, 02 and 05 and this file's review.
- **Sources.** The brief's row for this fork, plus `cli/templates/scripts/{run-summary.sh,flow-walker.sh,run-analytics.sh,autonomous-watcher.sh,lib/harness-run-lib.sh}` and `harness-runs/architecture_branch_reviews/feat_run_summary_file_arch_review/finding_4.md`. `docs/paid-team-layer-research.md` is PTL below.
- **Two framing changes, mid-round.**
  - "The scenes never use one another" (`_brief.md:24`). §3.1 states the rule and fits the map to it.
  - "Hosting is not ruled out" (`_brief.md:28`). §4.2 checks that the map closes none of the three deployment shapes.
- **Web, retrieved 2026-12-15:** the entry-points specification, import-linter's contract pages, uv's workspace page, the OTLP specification and the OpenInference repository. Searched and not found: whether import-linter needs a forbidden external package installed.
- **Three kinds of statement**, as in PTL → `## How this was researched`: **Documented** (a cited file or URL states it), **Inference**, **Unverified**. Unlabelled prose directly under a citation is Documented.

## 1. The boundaries, the inputs and the seam

**Two Python packages ship, one way round.** `devscene-flow-host` declares one runtime dependency, `graphscene` (`devscene-flow-host/pyproject.toml:6-8`), through an editable path source (`:15-16`). Its import-linter contracts hold `commands` over `host` over `records` and keep `graphscene` out of `records` (`:51-70`). GraphScene never imports it, and boundary tests enforce this from both sides (`.claude/context/conventions.md:34-35`).

**#497's inputs.** Every existing link between the packages is a file or a process wire, and none is code inside the flow host (`docs/scene-integration-layer-research/02-flow-host-module-map.md:137-147`). TraceScene is "a name only" (`:140`). Fork 06's layout is "a free run host … and a separate bridge package" (`06-suite-as-built.md:188`). PTL's rule is that "The core never imports the team module" (PTL:274).

**The scope sentence and the rule documents disagree.** The README added "the run's reporting: `devscene-run-summary`'s `report` verb … and its `write` verb" (`devscene-flow-host/README.md:7`). The module docstring and both conventions documents still send "another DevScene Python integration" to its own package (`__init__.py:1-7`; `.claude/context/conventions.md:35`, `:51`; `.claude/context/devscene-flow-host.md:9`). Finding 4 recorded route 2 and two `stale-rule` entries (`finding_4.md:42-48`). #621 → `## Decided` reverses the outcome.

**The seam** (`finding_4.md:14-19`, `:34-35`):

| Route | Modules | Stays or leaves |
|---|---|---|
| `report` | `host/run_reports.py` (`record_report`, `commit_run_reports`), `records/run_reports.py` | **stays.** `NodeSessions` records each `Completed` launch's return through `record_report` (`host/node_sessions.py:94`, `:345-402`), and the run driver commits the record (`commands/run_driver.py:84`, `:361`) |
| `write` | `WRITE_VERB` (`commands/run_summary.py:63`), `host/run_summary.py` (424 lines), `host/summary_templates/task_run.md` (36), `records/task_run_phases.py` (506), `records/task_run_review.py` (211) | **leaves.** No graph or phase row runs it. An engine session calls it (`plugin/instructions/plan_orchestration_instructions_autonomous.md:288`) |

**What the `write` route reads.**
- **Records.** `task_run_phases.py` imports nine sibling `records` modules: ledger, config, branch artifacts, round files, test-fix plans, unit commits and others (`records/task_run_phases.py:55-108`). `run_summary.py` reads the run-reports record (`host/run_summary.py:42-49`).
- **Host helpers.** `run_summary.py` also imports `host/atomic_file.py`, `host/machine_paths.py` and `host/observations.py` → `one_line` (`:34-40`). The first two import only the standard library (`host/atomic_file.py:12-16`; `host/machine_paths.py:40-44`). `one_line` is a two-line function (`host/observations.py:115-116`) in a module that imports `commit_points` (`:67`).
- **Not read.** It reads no node-session manifest, no stream and no `SessionUsage`, and imports no `graphscene`; a grep of the three modules finds none of them.

**Size (Inference, from `wc -l`).** About 1,390 source lines move. About 1,580 test lines move with them: `tests/test_run_summary.py`, `test_task_run_phases.py`, `test_task_run_review.py`, and the whole of `test_run_summary_command.py`.

## 2. Where the run summary goes

### 2.1 Three homes

| Home | Fits the framing? | Depends on | For | Against |
|---|---|---|---|---|
| **A. The TraceScene bridge** | Yes: DevScene meanings beside TraceScene | the flow host's `records`, and `tracescene` | One shipped package instead of two | Every run's summary ships with `tracescene`, which no adopter can opt out of. After TraceScene's extraction, a summary fix can wait on an external release. The package must exist, and be named for TraceScene, before TraceScene does |
| **B. TraceScene** | No. The summary renders ledger entries, review indexes and `**Assumption:**` lines (#494 → `## Decided`); a neutral package cannot read the flow host's records | — | — | Ruled out |
| **C. A DevScene reporting package** | Yes | the flow host's `records` only | Finding 4's route 1 already itemised it: "Create a `devscene`-prefixed package for the summary writer, for example `devscene-run-summary/`" (`finding_4.md:27-37`). The summary keeps no tie to whether TraceScene is built or extracted. It is needed now, and the bridge only once TraceScene exists | A second shipped package once the bridge is built (§5) |

**The overlap between the summary and a trace feed is small.** It is the ledger and the run-reports record. What the feed reads beyond those is fork 01's and fork 02's to fix, so this is Inference for the feed's side. Each side gets those readers from the flow host's `records` anyway, so a shared package saves no code.

**Verdict: C (Inference).** The one gain of A is a package fewer, and §5 shows most of that cost becomes list edits once paid. Against it, A ties every run's summary to `tracescene`, and A wins only if that import is an optional extra the summary never touches. A package named for TraceScene would then hold mostly a non-TraceScene report. C also matches the framing's "one bridge per scene" literally: the TraceScene bridge holds only the trace integration.

**Name.** I propose `devscene-run-report`, imported as `devscene_run_report`, because it will also hold the other engines' sections and run analytics (§2.3, §6). Finding 4's `devscene-run-summary` is an equal choice if the package stays summary-only.

### 2.2 The command split

The flow host's `report` verb imports `host/run_reports.py` (`commands/run_summary.py:42`), and that module imports `commit_points` (`host/run_reports.py:36-48`). `commit_points` imports `run_control` (`host/commit_points.py:79`), and `run_control` imports `graphscene` (`host/run_control.py:48`). A reporting package that owned `report` would therefore load the run machinery and GraphScene.

**Proposal (Inference):** the two verbs get two console scripts.
- The reporting package owns `devscene-run-summary` with `write`.
- The flow host renames its script for `report`, for example to `devscene-run-reports`, after the record it writes (`<branch>_reports.json`, `docs/watcher.md:70`).
- `run-summary.sh` picks the script by its first argument. It already passes its arguments through untouched (`cli/templates/scripts/run-summary.sh:2-6`, `:60`).

The plugin's literals `run-summary.sh write` and `run-summary.sh report` do not change (`plan_orchestration_instructions_autonomous.md:288`; `plugin/instructions/run_reports.md:28`).

### 2.3 The other engines' sections

#494 queues "The user-review engine's and the docs engine's sections" (#494 → `## Not this branch's work`). **Proposal (Inference):** they go in the same package, one reader and one template per engine beside the task run's: `records/user_review_run_*.py`, `records/docs_run_*.py`, `templates/<engine>_run.md`. The package mirrors the flow host's internal layers: `commands` over `render` over `records`. Its `records` reads summary-only facts and imports the flow host's `records` for shared ones.

## 3. The package map

### 3.1 The rule, and who depends on whom

**The rule** (`_brief.md:24`): no scene imports, depends on or reads the formats of another scene. Only DevScene uses the scenes, through its host and its bridges, and every mapping between two scenes' shapes lives on DevScene's side. A scene **may** offer generic support that another scene's integration uses, such as a listener, a callback, a sink protocol or an ingestion interface. That support must be shaped for any adopter and name no other scene.

**The generic seams this map uses (Inference):**
- **GraphScene's run observer** (fork 02) is a protocol any host implements.
- **TraceScene's writer interface** is an ingestion API any producer calls.
- **DevScene's side joins them.** The flow host implements the observer and writes its events to disk (§4.1). The bridge maps those events to TraceScene's shapes and calls the writer.

Neither scene names the other, and each seam has users outside DevScene: any GraphScene host, and any trace producer.

```
graphscene            jsonschema, referencing                      scene: uses no scene
tracescene            standard library (+ optional export extras)  scene: uses no scene
devscene-flow-host    -> graphscene                                DevScene host
devscene-run-report   -> devscene-flow-host (records only)         DevScene module
devscene-tracescene   -> devscene-flow-host (records only), tracescene   DevScene bridge, built with TraceScene
```

Every arrow points from DevScene to a scene, or within DevScene. No arrow joins two scenes. The bridge reads GraphScene's run events only as the flow host wrote them, in a file whose format is DevScene's (§4.1), so even the bridge does not read a GraphScene format directly. OpenInference packages integrations the same way: per-framework `openinference-instrumentation-<framework>` packages beside a neutral `openinference-semantic-conventions` package, in one monorepo (https://github.com/Arize-ai/openinference).

| Package | Holds | May depend on | Must never |
|---|---|---|---|
| `tracescene` | Its own event and span shapes: run, session, step, call, timing, parent links, optional cost. A generic writer (ingestion) interface any producer calls, with interchangeable destinations: a local store, and an exporter (§4.2). Views, exports and a CLI as fork 03 settles them | standard library; export libraries as optional extras | import, depend on or read the formats of `graphscene`, `ragscene` or any `devscene_*` package; carry a server's dependencies |
| `devscene-run-report` | Every engine's run summary section and the `devscene-run-summary` command (§2); later, run analytics (§6) | `devscene_flow_host.records` | import `tracescene`, `graphscene`, or the flow host's `host` or `commands` |
| `devscene-tracescene`, the bridge | The trace feed: the flow host's event and record files mapped to TraceScene events, with DevScene's meanings joined in and redaction applied (§4). This is where GraphScene run events become TraceScene spans | `devscene_flow_host.records`, `tracescene` | be imported by the flow host or by the reporting package |
| `devscene-flow-host` | Its rule-document scope, plus collection: `NodeSessions`, `record_report`, `commit_run_reports`, observations, and the writer of fork 02's run events to disk (§4.1) | `graphscene` | import any package above it |
| `graphscene` | Unchanged, apart from fork 02's run observer: a generic protocol any host implements, naming no other scene | as today | import or read the formats of any package above |
| `tracescene-server` | Ingest, store and viewer an adopter runs, only if shape (b) is built | `tracescene`'s shapes | be a dependency of the client or the bridge |

**Fork 02's events-to-spans adapter has one home: the DevScene bridge.** Fork 02 offered a `tracescene` extra or a separate adapter package (`02-graphscene-emission.md:193`). The first is ruled out by the rule above. **Inference:** so is a neutral adapter package outside DevScene, because it would be a package whose whole job is to make one scene use another. A GraphScene adopter without DevScene writes its own observer, which is their host's mapping in the same way the bridge is DevScene's. If such adopters appear, a worked example in TraceScene's documentation serves them without a dependency.

### 3.2 The import contracts

- **Import-linter cannot narrow an external package.** It forbids external packages "root level" only, "`django`, but not `django.db.models`", and needs `include_external_packages = True` (https://import-linter.readthedocs.io/en/stable/contract_types/forbidden/). So "`records` only" is checked by an AST boundary test in each DevScene package, like the flow host's `_names_from_root` check (`devscene-flow-host/tests/test_boundary.py:102`).
- **Records only becomes true when two helpers move down.** `atomic_file` and `machine_paths` move from the flow host's `host` to its `records`; both are standard-library only, and `records` may hold them under its rule (`.claude/context/devscene-flow-host.md` → `## The internal layers`). `one_line` is copied rather than imported (Inference).
- **Each scene's guard** is the GraphScene pattern: a boundary test that refuses any undeclared import, plus layer contracts. They "travel with the library when it is extracted" (`graphscene/README.md:72`). Each scene's boundary test lists every other scene by name, so that a forbidden scene import fails with a clear message rather than as a generic undeclared import (Inference).
- **The flow host's guard.** A `forbidden` contract, `devscene_flow_host` against `devscene_run_report`, `devscene_tracescene` and `tracescene`, extends the two already there (`pyproject.toml:55-70`). Its boundary test already refuses undeclared imports (`tests/test_boundary.py:53-55`).

## 4. Wiring at run time

### 4.1 Files, written by the collector and read by the bridge

Fork 02 proposes a GraphScene run observer whose events must be written through, "one durable append per event", because a killed process emits no end events (`02-graphscene-emission.md` → `### 4.6`). It also assumes the bridge owns that observer (`:207`). **This fork proposes a split (Inference).**
- The flow host owns the durable writer: an observer composed by `fan_out` beside `NodeSessions`, appending events to a file under the run's log directory in a format the flow host owns. Writing what GraphScene and the launches report is collection, which the framing keeps in the host. `NodeSessions` already writes streams and a manifest the same way (`host/node_sessions.py:1-35`).
- The bridge reads that file and maps it into TraceScene. The flow host never needs the bridge in process.
- The alternative is an entry-point plug-in, in which "an installed distribution … advertise[s] components it provides" (https://packaging.python.org/en/latest/specifications/entry-points/). It puts a dynamic import in the run driver that the flow host's boundary test lists as "Deliberately not covered" (`devscene-flow-host/tests/test_boundary.py:14-17`). Keep it in reserve for a view that must be live inside a drive.

**Engine sessions too.** Engine sessions are launched by the watcher, which writes their stream to `<log>.stream.jsonl` (`cli/templates/scripts/autonomous-watcher.sh:264`). `run-analytics.sh` records each session from that stream into `run-analytics.json` (`run-analytics.sh:1-13`). **Inference:** the feed takes engine sessions from `run_analytics/<branch>/run-analytics.json`, which the watcher commits after every session (`autonomous-watcher.sh:4429-4463`), and node passages from the event file.

**Idempotent and re-derivable (Inference).** A drive killed mid-node, or a remote job ended at its time limit, never reaches an "after the drive" step. So the feed must:
- key every record by a stable id (session id, run-mode call, event index) and skip what the store already holds;
- run at the start of the next drive, or from the watcher after any session, as well as at drive end.

A continuing remote job sees only committed files. The event file, `run-analytics.json`, the run-reports record and the ledger must all be committed for the feed to be re-derivable there. When they are committed is fork 05's.

### 4.2 Deployment shapes

| Shape | Adds to the map | Risks and costs (Inference unless cited) |
|---|---|---|
| (a) Local, file-backed | nothing | one machine; a remote job's trace survives only through committed files (§4.1) |
| (b) Self-hosted by the adopter, as Langfuse and Phoenix self-host (`06-suite-as-built.md:50-51`) | `tracescene-server` and its image; an exporter destination | a credential on every run machine, runners included; network egress through the sandbox's policy (**Unverified** for the process the feed runs in); a server to version and migrate |
| (c) Hosted by the maintainer | nothing beyond (b) in code | the maintainer holds adopters' prompts and code, with the exposure PTL → `## Decision (maintainer, 2026-11-24)` names; uptime and support |

**What keeps (b) and (c) open (Inference):**
1. The bridge writes only through TraceScene's writer interface, never to a store's files.
2. The server wire is OTLP, "a general-purpose telemetry data delivery protocol" whose traces signal is stable (https://opentelemetry.io/docs/specs/otlp/).
3. A server is its own distribution.
4. The bridge redacts before any destination, reusing `machine_paths` (`host/run_summary.py:10-14`).
5. The endpoint goes in configuration through `schemas/` first; the key comes from the environment.

## 5. What a new shipped package costs

| Where | What names the packages | Generic? |
|---|---|---|
| `devscene.config.json` → `layers`; conventions document; `scripts/python-service.sh` `PACKAGES` and its `case` rows (`:104`, `:111-121`); gate 13 legs | one entry each (`conventions.md:180`) | no |
| `cli/src/flowHost/layout.ts` | `FLOW_HOST_PACKAGES` (`:29`); `FLOW_HOST_PROJECT`, the synced project (`:31-32`) | list yes; project no |
| `stage.ts:51`, `generators/flowHostPackages.ts:84`, `writeProtection.ts:335`, `doctor/checks.ts:5627` | loops over `FLOW_HOST_PACKAGES` | yes |
| `harness-run-lib.sh` | the mirror names, including `HR_FLOW_HOST_GRAPHSCENE` (`:7104-7119`); `hr_flow_host_exec`'s `PYTHONPATH`, spelled for two packages (`:7236`) | **no** |
| `run-summary.sh:50-53`, `flow-walker.sh:224` | each checks the mirror names are set | no |
| `cli/test/flow-host-provision.test.mjs` | holds the mirrors equal (`layout.ts:11-16`) | — |
| Prose naming the flow host as `devscene-run-summary`'s owner | `run-summary.sh:4-5`, `cli/test/run-summary-script.test.mjs:2`, `docs/watcher.md:70`, the self-adopted `scripts/` copies (re-render) | — |

**Generalise once, in the first branch (Inference).** Turn `PYTHONPATH`, `HR_FLOW_HOST_GRAPHSCENE` and the two scripts' mirror checks into a package list mirroring `FLOW_HOST_PACKAGES`. The second package after that becomes a list edit plus its layer entry, conventions document, service row and gate legs. No source prices this in hours (**Unverified**).

**Which project the environment is synced from.** Today `HR_FLOW_HOST_PROJECT` is the `--project` of both `uv sync` (`harness-run-lib.sh:7159`) and every `uv run` in `hr_flow_host_exec` (`:7233-7237`). Through it run the run driver and `flow-walker.sh`.

| Option | How | Cost and risk (Inference) |
|---|---|---|
| Sync from the top package | the reporting package's project becomes the synced one | Every walker and driver run provisions and runs from that package's lock. A broken reporting lock stops every run. The name `FLOW_HOST_PROJECT` stops saying what it is |
| uv workspace root at `<scriptsDir>/python/` | "the workspace shares a single lockfile"; `uv run --package` targets a member (https://docs.astral.sh/uv/concepts/projects/workspaces/) | One lock to re-lock and one environment. A broken lock still stops every run, but there is one lock, re-locked in one step. Replaces two per-package locks and the "lock follows GraphScene" test (`conventions.md:178`) |
| Two environments | the flow host's as today; a second for the reporting package | A reporting failure cannot stop a walk. Second provisioning, second marker, more mirrors |

**Lean: the workspace (Inference).** Each new package would otherwise add a lock that every chain re-lock must follow (`conventions.md:178`). The isolation two environments buy does not cover the main risk, which is that a stale lock is caught only at run time, under `--frozen`.

## 6. Run analytics

`run-analytics.sh` (729 lines) and its `jq` libraries (1,038 + 746 lines) record each headless session from the stream, sub-agent transcripts and gate rounds, and render `run-analytics.md` (`cli/templates/scripts/run-analytics.sh:1-36`). The watcher calls it after every session and commits the result (`autonomous-watcher.sh:3874`, `:4463`).

| Home | For | Against |
|---|---|---|
| Shell asset, as today | ships and works; no package cost | a second parser of the stream beside `ClaudeExecutor`'s `SessionUsage` (`host/claude_executor.py:86-106`) |
| Ported into `devscene-run-report` | it is a DevScene report needed without TraceScene; one place for every run report | about 2,500 lines to port and re-test; the watcher keeps calling it for engine sessions |

**Recommendation (Inference).** Leave it as shell through the writer's move. Port it into the reporting package when its stream parsing is next touched, keeping `run-analytics.json`'s schema and the watcher's call. The bridge reads its JSON (§4.1) rather than owning it.

## 7. RagScene's bridge, named only

A `devscene-ragscene` bridge would hold RagScene's index configuration over DevScene's corpus, the `devscene-docs` server name and its permission string, and retrieval over past run artifacts (`06-suite-as-built.md:95`). Under §3.1's rule, it, not RagScene, would index any TraceScene or GraphScene record; it may need no Python package at all, since the link is "pulled by agents, with no hooks" (`02-flow-host-module-map.md:135`).

## 8. When extracting TraceScene pays

**The precedents.**
- **GraphScene** stays here while DevScene's flows "keep changing GraphScene's engine", and is extracted before authoring "because authoring only adds to the API". Adopter integration "lands with or before extraction" (#425 → **Extraction:**, **Adopter integration:**).
- **RagScene's** extraction is the last of ten steps, with the exit criterion "`ragscene index` and `search` work on a non-harness directory" (`docs/rag-extraction-research/README.md` → `## 7.`, step 10).

**Conditions (Inference).** Extraction pays when:
1. TraceScene's shapes stop moving with DevScene's branches. A proposed test: two branches add to the feed without touching `tracescene/`.
2. A use without DevScene works from a clean machine.
3. Something outside the repository consumes it: the intended skills project, or Studio.
4. Or earlier: a server shape is committed to, since an image and migrations want their own release cadence.

Because no scene depends on another, TraceScene's extraction does not wait on GraphScene's. **Until then (Inference):** TraceScene lives as `tracescene/` at the root, a sibling of `graphscene/`, with its own boundary test from the first commit. Under C, nothing DevScene needs in every run waits on it.

## Proposed answer

1. **The run summary writer's home (Q5): a DevScene reporting package, `devscene-run-report`, not the TraceScene bridge** (§2.1). It takes the `write` route, the `devscene-run-summary` console script and, later, the user-review and docs sections (§2.3) and run analytics (§6). It imports only `devscene_flow_host.records` (§3.2).
2. **The bridge (Q3), `devscene-tracescene`,** is built with TraceScene. It holds only the trace feed, including the mapping from GraphScene's run events to TraceScene's spans. The feed reads the flow host's event file, `run-analytics.json`, the run-reports record and the ledger, idempotently (§4.1), and writes through TraceScene's writer interface after redaction (§4.2).
3. **`devscene-flow-host`** keeps collection, including the `report` verb under its own console script (§2.2) and fork 02's durable event writer (§4.1). It moves `atomic_file` and `machine_paths` into `records`, and gains a forbidden contract (§3.2). Its scope sentence returns to the rule documents' wording plus "records what its launches and agents report".
4. **`tracescene`** and **`graphscene`** stay scenes under §3.1's rule: neither imports, depends on or reads the other. Each offers a generic seam: the run observer, and the writer interface. Only the DevScene bridge joins the two. There is no scene-to-scene adapter package, and a non-DevScene GraphScene adopter maps events in its own host.
5. **Scripts and CLI** change as in §5. The plugin is unchanged.
6. **Extraction** follows §8.

## Follow-up branches

1. `refactor_run_summary_package` — Create `devscene-run-report/` and move the `write` route into it. Split the console scripts and move the two helpers into `records`. Generalise the shipped layout to a list and settle the environment (§5). Waits on nothing; lands before #494's run-driver Done summary item (fork 05).
2. `chore_flow_host_scope_restatement` — Hand-edit both conventions documents to the post-move scope and the scene rule, and write the new package's document in the supervised `/devscene:analyze` pass. Waits on 1.
3. `feat_run_summary_engine_sections` — Add the user-review and docs engines' sections to the reporting package. Waits on 1.
4. `feat_tracescene_core` — Create `tracescene/` with its shapes, its writer interface and local store, a CLI and a boundary test naming every other scene. Waits on fork 03's answer.
5. `feat_devscene_trace_feed` — Create the bridge, reading the flow host's event file and the committed records idempotently. Waits on 4 and on fork 02's observer and event-writer branch.
6. `refactor_run_analytics_port` — Port `run-analytics.sh` into the reporting package with its schema unchanged. Waits on 1.
7. `feat_tracescene_otlp_destination` — Add an OTLP exporter destination. Waits on 5 and on the maintainer choosing (b) or (c).
8. `chore_tracescene_extraction` — Move `tracescene/` out under §8. Waits on its conditions.
9. `feat_tracescene_server` — Only if (b) is chosen. Waits on 7 and 8.

## Dependencies on other forks

- **Fork 01:** the overlap in §2.1, and its own proposal that the renderer imports `devscene_flow_host.records` one-way (`01-reporting-as-built.md:123`), which §3.2 adopts.
- **Fork 02:** its observer, with two differences for the synthesis. Its adapter-home options both fall under §3.1, so the mapping is the bridge's. And fork 02 assumes the bridge owns the observer (`02-graphscene-emission.md:207`), where this fork puts the durable writer in the flow host and the mapping in the bridge (§4.1).
- **Fork 03:** TraceScene's shapes and its local store.
- **Fork 05:** who calls `write`, and when the event file and records are committed. This fork requires only that flow-host code call the reporting package as a process.

## Open questions

1. **The reporting package's name**, `devscene-run-report` or `devscene-run-summary`, and the flow host's new name for `report`.
2. **The environment:** a workspace, the top package's project, or two environments (§5). A clean adopter provision and a run copy would settle it.
3. **Whether a trace must be live inside a drive**, the only case for the entry-point plug-in (§4.1).
4. **Which deployment shapes to build, and the default redaction** for a trace leaving the machine (§4.2).

## Fork verdict

The run summary's `write` route moves cleanly. It reads only the flow host's `records` and two standard-library helpers that can move down into `records`; the `report` verb, whose imports reach GraphScene, stays in the host under its own console script. Corrected, the overlap between the summary and a trace feed is only the ledger and the run-reports record. Putting the summary in the TraceScene bridge would therefore tie every run's summary to `tracescene` for the saving of one package. I now recommend finding 4's route 1: a DevScene reporting package now, and a TraceScene bridge, the one place GraphScene events become TraceScene spans, when TraceScene is built. The trace feed reads files the flow host writes as collection, so no scene uses another, the flow host never loads the bridge, and the feed can be re-derived after a killed drive on any of the three deployment shapes. I am confident in the import facts and the dependency direction, and moderately confident in the wiring and environment choices, which depend on forks 02 and 05 and on a real provision.

## Review response

- **MF1** — Applied, route (i). `report` stays in the flow host under its own console script, `run-summary.sh` dispatches by verb, the import chain is cited, and "three helpers" is gone (§2.2, §3.2, verdict).
- **MF2** — Applied. The overlap is restated as the ledger and the run-reports record, with Inference for the feed's side, and A and C are re-weighed on it (§2.1).
- **SF1** — Applied. Both `--project` uses are named, the claim "one-constant" is dropped, and three options are weighed with a lean to a uv workspace (§5, Open question 2).
- **SF2** — Applied. Added `flow-walker.sh:224`, `flowHostPackages.ts:84`, the prose rows and the re-render, and `flow-walker.sh` is now in the generalise step (§5).
- **SF3** — Applied, and it moved the recommendation from A to C. Finding 4's route 1 is cited, and the `tracescene` coupling is in A's against column (§2.1).
- **SF4** — Applied. The user-review and docs sections go in the reporting package with a module layout (§2.3). Engine sessions reach the feed through `run-analytics.json` (§4.1).
- **SF5** — Applied. The feed is idempotent and re-run at the next drive or from the watcher, and the files that must be committed are named, with timing left to fork 05 (§4.1).
- **SF6** — Applied: §2 folded into §1, §7 cut to two sentences, the entry-point route reduced to one bullet, the obvious analytics rows dropped, the Proposed answer shortened, §4.2's points shortened, verdict cut to six sentences.
- **NtH1** — Applied; the literal is cited to `test_boundary.py:14-17`.
- **NtH2** — Applied; the whole command test file is counted (§1).
- **NtH3** — Applied; 1,038 + 746 `jq` lines, port about 2,500 lines (§6).
- **Framing "The scenes never use one another", and its refinement allowing generic support (`_brief.md:24`), received during the revision** — Applied. §3.1 names the two generic seams: GraphScene's run observer and TraceScene's writer interface. The rule is stated in §3.1 and every scene's row carries it. Fork 02's adapter options are both ruled out, and the mapping lives in the bridge (§3.1). The extraction condition tying TraceScene to GraphScene's extraction is dropped (§8).
