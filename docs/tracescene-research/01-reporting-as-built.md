# TraceScene research — Run reporting as built

**Who reads this:** the maintainer settling #621, the synthesis author, and the planners of the follow-up branches that move the run summary writer and build a trace feed. **It owns:** an inventory of every record a DevScene run writes about itself today: its producer, package, path, format, commit route, whether it survives a remote job, and its readers, per engine and launch route. It also owns the split of those records into **collection** (stays in `devscene-flow-host`) and **rendering or writing a report** (leaves), with the line-exact seams between the two. **It does not own:** what GraphScene should emit (fork 02), how trace products work (fork 03), the package map and its wiring (fork 04), or how the moved writer's records get committed and when (fork 05).

## How this was researched

- **Date and route.** 2026-12-15, on branch `chore_tracescene_research` at `b0917748`, in `../devscene-chore_tracescene_research`. Issues #621 and #494 were read with `gh issue view`. Only `grep`, `sed`, `wc`, `ls`, `git show`, `git log` and `gh issue view` were run; no test, driver, watcher or wrapper. The revision also read the Studio repository at `/Users/daniel/Work/devscenestudio`, commit `7a4b15b` (2026-12-10).
- **Sources.** `devscene-flow-host/src/devscene_flow_host/{commands,host,records}/`, `devscene-flow-host/{README.md,pyproject.toml}`, `graphscene/src/graphscene/model/{run_control,walk_state}.py`, `scripts/{run-analytics,autonomous-watcher,run-summary,remote-run,autonomous-format-stream}.sh`, `scripts/lib/{unit-commit-lib,harness-run-lib}.sh`, `cli/templates/github/workflows/devscene-run.yml`, `schemas/devscene.config.schema.json`, `cli/src/generators/{stateDir,repoRoot}.ts`, `.gitignore`, `plugin/instructions/` (task, user-review and docs autonomous forks, `run_reports.md`, `dispatch_discipline_instructions.md`), `plugin/commands/branch-status.md`, `plugin/agents/statistics-plan-writer.md`, `harness-runs/architecture_branch_reviews/feat_run_summary_file_arch_review/finding_4.md` (commit `0e1ffb1b`), `ROADMAP.md`, `docs/scene-integration-layer-research/02-flow-host-module-map.md`.
- **No web search.** This question is about this repository's records.
- **Three kinds of statement**, as in `docs/paid-team-layer-research.md` → `## How this was researched`: **Documented** (a cited file states it), **Inference** (this fork's conclusion), **Unverified**. Prose under a citation with no label is Documented. In tables, *(I)* marks Inference.
- **Searches that found nothing.** No reader of `<s>/run_summaries/<branch>.md` but a person: `run_summaries` over `plugin/`, `scripts/`, `cli/src/`, `cli/templates/` hits only the writer, the artifact table, the state-directory generator and prose. No `graphscene` import in the four writer modules or the helpers they import. No Studio code reads any run record: `run-analytics|run_analytics|branch_statistics|flow_progress|registry.json|harness-runs|stateDir` over Studio's `src/` and `tests/` at `7a4b15b` finds nothing.

## 1. The records

`<s>` is `<stateDir>` (here `harness-runs/`); `<log>` is `<s>/autonomous_logs/<branch>.log`. **Remote** means a run in a GitHub Actions job (`cli/templates/github/workflows/devscene-run.yml`).

### 1.0 Which records exist, per engine and route

The run driver runs only for the `task` engine (`scripts/autonomous-watcher.sh:3932-3937`; `host/phases.py:87-101`, `PHASE_TABLES` holds `task` only) and only when `execution.scriptDrivenPlanning` is on, which defaults to `false`; "a user-review run is unchanged" (`schemas/devscene.config.schema.json:373-376`). The docs engine keeps "no statistics, no flow-progress ledger" (`plugin/instructions/docs_orchestration_instructions_autonomous.md:25`); "the committed checkboxes are the ledger" (`:59`). Only the task engine's autonomous fork writes the run summary and the reports record (§1.2).

| Record | Task, pilot on | Task, pilot off | User-review | Docs |
|---|---|---|---|---|
| Run analytics (§1.3) | yes | yes | yes | yes |
| Ledger `flow_progress/` | yes, driver setup row | yes, engine session | yes, re-seeded per round (`autonomous_pause_and_ledger.md:100-102`) | no; the docs checklist instead |
| Run reports record, run summary | yes | yes | no | no |
| Observations, digest | yes, driver function nodes | yes, engine session | yes, engine session (`user_review_fixes_instructions_autonomous.md:189`, `:221`) | no *(I: not named in its fork)* |
| Branch statistics | `statistics`, driver row | `statistics`, engine session | `statistics-update` (`user_review_fixes_instructions_autonomous.md:122-130`) | no |
| Node streams, manifest, `SessionUsage`, `observations.json`, walk state | yes | no | no | no |

So the in-process collector (§2) exists only for pilot task runs. Across every engine and route, the one machine-readable record that always reaches the branch is `run-analytics.json`, recorded by the watcher after every launch (`autonomous-watcher.sh:3862-3874`), subject to the exceptions in §1.3.

### 1.1 Written by the run driver (`devscene-run-driver`, `devscene-flow-host`; task engine, pilot on)

| Record | Path, format | Producer | Committed: by what, when | Remote job | Readers |
|---|---|---|---|---|---|
| Node session streams | `<log stem>.planning/<seq>-<node>.stream.jsonl`, raw `stream-json` | `NodeSessions.open` (live) or `_record_usage` (`host/node_sessions.py:12-16`, `:251-258`) | Never (`.gitignore:44-45`) | Lost: not in the bundle (`scripts/lib/harness-run-lib.sh:6323-6340`), whose upload is the job's only one (`devscene-run.yml:1079-1087`) | A person |
| Run stream | `<log stem>.stream.jsonl`, engine and node sessions alike | `_record_usage` (`host/node_sessions.py:258`); engine sessions by the watcher's `tee -a` (`autonomous-watcher.sh:3920`), on every route | Never | Lost, as above | `run-analytics.sh` (`:1-4`), the usage gate (`autonomous-format-stream.sh:6-10`), the stall watchdog (`autonomous-watcher.sh:82`) |
| Node-session manifest | `<log stem>.planning/node-sessions.jsonl`, `{"session_id","seq","node"}` per line | `_record_usage` (`host/node_sessions.py:22-27`, `:104`, `:259-265`) | Never | Lost | `run-analytics.sh` mode `sessions` (`:68-78`) |
| Formatted run log | `<log>` | The formatter fed by `NodeSessions` (`host/node_sessions.py:12-20`) and the watcher's pipe; narration prefixes (`commands/run_driver.py:34-41`) | Never | As `run.log` in `harness-state`, for the user only (`harness-run-lib.sh:6330`, `:6377-6379`; retention 400, `devscene-run.yml:1087`) | A person; `branch-status` tail (`branch-status.md:51`) |
| Run reports record | `<s>/run_summaries/<branch>_reports.json`, `{"reports":{"<agent>":{"returns":n,"corpus_staleness":[…]}}}` | `record_report` (`host/run_reports.py:66-99`) from `NodeSessions._record_report` on a reporting agent's `Completed` launch (`host/node_sessions.py:345-367`, `:402`) | `commit_run_reports` in the driver's `finally`, artifact `run-reports`, with push (`commands/run_driver.py:359-364`; `host/run_reports.py:102-127`; `unit-commit-lib.sh:649-651`) | Yes, **unless** the drive is killed: the `finally` does not run, and a stall restart resets tracked files to the last commit (`harness-run-lib.sh:4636`), so a modified record is lost *(I)* | Only `read_run_reports` (`records/run_reports.py:4-12`) |
| Improvement observations | `<s>/improvement_observations/<branch>.md`, Markdown `## <problem>` entries | `Observations` (`host/observations.py:1-56`): session rows from `NodeSessions` (`host/node_sessions.py:342`), refused calls, stale documents, silent failures, closing entries (`host/closing_observations.py:1-20`) | `Observations.finish` at drive end (`commands/run_driver.py:360`), and the observations row's `commit` node, artifact `observations`, `Do` tick (`host/observations_step.py:10-14`; `unit-commit-lib.sh:637-639`) | Committed, but its uncommitted-entries record `observations.json` sits in `<log stem>.planning/` (`commands/run_driver.py:28`, `:315`) and is lost with the runner, so a killed drive's unlanded entries are lost on a job | `read_task_run_phases` (`records/task_run_phases.py:30-32`); a person |
| Clarification digest | `<s>/clarification_digests/<branch>.md` | `write_clarification_digest`, a function node (`host/clarification_digest_step.py:7-15`; `host/clarification_digest.py:1-12`) | The row's `commit` node, artifact `clarification-digest`, `Dc` tick, push (`clarification_digest_step.py:16-25`; `unit-commit-lib.sh:645-647`) | Yes | `read_task_run_phases`; a person |
| Ledger | `<s>/flow_progress/<branch>_progress.md` | The setup graph's `write_ledger` node and every tick (`host/engine_run.py:19-24`; `records/ledger.py:121-122`) | Artifacts `ledger`, `ledger-flip`, `graph-hash` (`unit-commit-lib.sh:617-627`) | Yes | The watcher, driver, engine sessions, `branch-status`, `read_task_run_phases` |
| Walk state and side stores | `<s>/.flow_walker_state/<flow>/<branch>.json`, "a position, never a history"; `round_refusals/`, `revision_findings/`, `printed_reads/` each `<quote(branch)>.json` | `host/store.py:26-39`; `walk_state.py:9`; `host/refusals.py:85-94`, `host/revision_findings.py:40-47`, `host/printed_reads.py:122-130` | Never (`.gitignore:51`) | Carried for the next job only: every `<enc>.json` at any depth (`harness-run-lib.sh:6326-6329`, `:6343-6345`, `:6370-6374`; encoding `:6491-6503`) | The flow host |

### 1.2 Written by an engine session or an agent

| Record | Path, format | Producer | Committed: by what, when | Remote job | Readers |
|---|---|---|---|---|---|
| Run summary (task only) | `<s>/run_summaries/<branch>.md`: `# Run summary — <branch>`, one `## Task run` section appended once (`host/run_summary.py:90-91`, `:386-408`) | `devscene-run-summary write` (`commands/run_summary.py:123-140`) via `run-summary.sh` (`:1-15`), Override L step 2 (`plan_orchestration_instructions_autonomous.md:283-289`) | Engine session, artifact `run-summary`, push, after the `D` flip, "the run's last commit" (`:289`, `:338`; `unit-commit-lib.sh:653-655`) | Yes, when the session reaches Phase D | A person; `branch-status` reading it is queued (#494 → *Not this branch's work*) |
| Done summary | Text in `<log>` | Engine session (`plan_orchestration_instructions_autonomous.md:290-296`) | Never | In `run.log` | A person |
| Run reports, session route (task only) | As §1.1 | `devscene-run-summary report` (`commands/run_summary.py:143-148`) after a reviewer return the session received (`run_reports.md:24-31`) | Session, `--artifact run-reports --push` (`run_reports.md:29`) | Yes | As §1.1 |
| Branch statistics | `<s>/branch_statistics/<branch>/statistics.md`, `## Summary` success rate | The `statistics-plan-writer` agent writes the file (`plugin/agents/statistics-plan-writer.md:3-4`), dispatched by the driver row (`host/statistics_step.py:1-25`) or the session | `statistics` (`Ds` tick) or `statistics-update` (`unit-commit-lib.sh:629-635`) | Yes | `read_task_run_phases` (`:28-29`); `branch-status` (`:84`) |
| Dispatch additions | `<s>/dispatch_additions/<branch>.md` | Engine session (`dispatch_discipline_instructions.md:78`, `:85`) | `dispatch-additions` (`:119`; `unit-commit-lib.sh:641-643`) | Yes | `read_task_run_review` |
| Pause note | `<s>/PAUSE_PROGRESS.md` | Session or driver (`host/run_records.py`, `write_pause`) | Never (`.gitignore:57`) | In the bundle (`harness-run-lib.sh:6325`) | The next job, the user's mirror (`:6370-6371`) |

### 1.3 Written by the watcher and the remote job

| Record | Path, format | Producer | Committed: by what, when | Remote job | Readers |
|---|---|---|---|---|---|
| Run analytics | `<s>/run_analytics/<branch>/run-analytics.json` (schema 4: `sessions`, `rounds`, `gate_logs`, `work_intervals`, `.run`) and `run-analytics.md` | `scripts/run-analytics.sh` with two jq libraries (`:1-24`, `:100-122`), from the run stream, manifest, sub-agent transcripts (`:27-36`), gate lane, work intervals | `record_run_analytics` after every launch, before classification, subject `chore: Record run analytics for <branch>`, push outside a job (`autonomous-watcher.sh:60-71`, `:1440-1441`, `:3871-3874`, `:4429-4510`) | Pushed by `Push the branch` (`:765-771`; `devscene-run.yml:1050-1058`), **unless**: a stall kill or push refusal is tearing the run down, when it returns at once (`autonomous-watcher.sh:4466-4474`, `:1981-1985`); or the `Run DevScene` step's `timeout-minutes` kills the job first (`devscene-run.yml:1023-1025`). On a job the stream goes with the runner, so that launch's sessions are never recorded *(I)* | `branch-status` (`:58`); a person |
| Work intervals | `<log stem>.work-intervals.jsonl` | `record_work_event` (`autonomous-watcher.sh:4410-4427`) | Never | Lost; "survives only through that committed record" (`:769-771`; `run-analytics.sh:91-92`) | `run-analytics.sh` (`:80-92`) |
| Gate round logs | `<s>/test_run_logs/<branch>/<label>.{log,verdict,gates.tsv,…}` | The gate scripts (names from `run-analytics.sh:38-56`) | Never; machine-local (`repoRoot.ts:185-195`; `.gitignore:90-91`) | Lost (bundle list above) | `run-analytics.sh` (`:38-66`); the test fix plan writer |
| Registry, watcher log | `autonomous_logs/registry.json`, `watcher.log`, main checkout | Watcher (`autonomous-watcher.sh:1408-1415`) | Never | — | `branch-status`, `cli/src/core/runRegistry.ts` |
| Job status | bundle `status.json` from `autonomous_logs/remote_status.json`, fixed schema | The job; else derived from the registry (`harness-run-lib.sh:6323`, `:6381-6407`, `:6772-6776`) | Never; artifact `harness-state` | The cross-job record | `remote-run.sh sync`/`status`/`continue`/`poll`, the next job (`:6368-6370`) |
| GitHub state | `devscene:` labels on issue and PR, a progress comment, draft/ready, a step-summary table | `remote-run.sh` (`:290`, `:329`, `:350`, `:973-975`, `:5015`) | On GitHub, not in git | Yes | The maintainer on GitHub |

### 1.4 GraphScene's rows

GraphScene hands the host one `Launch` per session whose run returned a result (`seq`, `node`, `agent`, `attempt`, `max_attempts`, `result`, `undelivered_strikes`) through `LaunchSink.record`, and one `CallRun` per function-node call through `CallSink.record_call` (`graphscene/src/graphscene/model/run_control.py:82-117`). Neither carries a time, a cost or a run identity, and GraphScene writes no file for them. `NodeSessions` is the `LaunchSink`, `CallSink`, `UsageSink` and `StreamSink` in one (`host/node_sessions.py:1-4`). `record_call` "writes no file, no row, no observation and no narration line" (`:70-73`), so **function-node calls leave no record** beyond the tick and commit they make.

`SessionUsage` is richer: `started_at`, `duration_seconds`, `session_id`, `total_cost_usd`, cache tokens, `model_usage`, `permission_denials`, `withheld_tools`, the stream, `returncode`, the validated `return_document` (`host/claude_executor.py:86-106`). It is reported once per run that returned a result (`:285`), never for a run the total-run timeout cancelled (`:9-13`).

## 2. One session, two collectors

On a pilot task run a node session is recorded twice, by collectors that share no code:

1. **In process.** `ClaudeExecutor` → `SessionUsage` → `NodeSessions`, paired with GraphScene's `Launch` (`host/node_sessions.py:312-321`), keeping only seq, duration and cost as an observations row (`:323-342`). Tokens, `model_usage` and `started_at` are dropped *(I: no line writes them)*.
2. **After the session.** `run-analytics.sh` re-reads it from the run stream and sub-agent transcripts, using the manifest only as a label (`run-analytics.sh:68-78`).

Every engine session, on every engine and route, has only the second collector: the watcher launches it outside the flow host (`autonomous-watcher.sh:3862-3869`), so no `SessionUsage` exists *(I)*. Sub-agent figures exist only in the second (`run-analytics.sh:27-36`).

**Inference.** The only record covering every session of every engine, with cost, tokens and time, is `run-analytics.json`, produced by bash and jq outside every Python package. The in-process data is richer per node but reaches no durable record except the observations row, and exists only on pilot task runs. A trace feed on the flow host's sinks alone misses engine sessions, sub-agents and every non-pilot run; one on `run-analytics.json` alone misses the graph's structure.

## 3. Collection versus rendering

Working definitions *(Inference, fitted to the README's split of `report` and `write`, `devscene-flow-host/README.md:7`)*: **collection** turns an event the host witnesses into a record when it happens; **rendering** reads records after the fact into a document for a person.

| Record or code | Kind | Where today | Note |
|---|---|---|---|
| `ClaudeExecutor`, `SessionUsage`, `UsageSink` | Collection | `host/claude_executor.py` | The host's executor |
| `NodeSessions`: streams, manifest, log, pairing | Collection | `host/node_sessions.py` | Manifest is a file wire (`02-flow-host-module-map.md:137`) |
| `record_report`, the reports record | Collection | `host/run_reports.py:66-99` | "In scope" (`finding_4.md`) |
| `commit_run_reports` | Writing (branch record) | `host/run_reports.py:102-127` | Fork 05 |
| `write` verb, `render_task_run_section`, `append_task_run_section`, template | **Rendering and writing** | `commands/run_summary.py:123-140`, `host/run_summary.py` | "Feeds GraphScene nothing" (`finding_4.md`) |
| `read_task_run_phases`, `read_task_run_review` | Rendering input | `records/task_run_{phases,review}.py` | No other importer (grep) |
| `read_run_reports` | Rendering input | `records/run_reports.py:122` | One caller, `_write` (`commands/run_summary.py:128`) |
| `Observations` event methods | Collection | `host/observations.py:173-248` | Called as events happen |
| `Observations` file text, record, commit | Writing a report | `host/observations.py:250-409` | Collection and rendering in one object |
| Closing observations, clarification digest | Rendering | function nodes | Read after the fact, run as graph steps |
| Branch statistics | Rendering, by an agent | `statistics-plan-writer` | |
| `run-analytics.sh` | Collection **and** rendering | `scripts/`, bash | JSON from streams; `.md` from `run-analytics-report.jq` (`:14-24`) |
| Work intervals, registry, stream tee | Collection | watcher | Launch events only the watcher sees |

Two consequences *(Inference)*. Only the summary's `write` path is pure rendering with a clean edge; observations and the digest mix the two inside graph function nodes. And the largest renderer, run analytics, already sits outside the flow host in bash, and its format is DevScene's own (schema 4, the manifest's node labels, DevScene's gate lane).

## 4. The seams, line-exact

1. **Command dispatch.** `commands/run_summary.py:109-120` routes `write` and `report` in one `main`, sharing `_repo_root`, `_needles` and the error scheme (`:58-68`, `:184-207`). `report` keeps its scratch-file check (`:151-161`) and return parsing (`:164-181`).
2. **Writer to helpers.** `host/run_summary.py` imports `replace_file` from `host/atomic_file.py` (`:34`), the machine-path functions (`:35-39`), `one_line` from `host/observations.py` (`:40`), `LEDGER_DIRECTORY` (`:41`) and the reports types (`:42-48`). `atomic_file.py` and `machine_paths.py` import only the standard library (`atomic_file.py:12-16`; `machine_paths.py:40-44`); `one_line` is two lines (`observations.py:115-116`).
3. **Readers to records.** `task_run_phases.py` imports `branch_artifacts`, `config`, `errors`, `git_tracked`, `ledger`, `readiness`, `round_files`, `test_fix_plans`, `unit_commits` (`:55-108`); `task_run_review.py` imports five of them and `Unreadable` (`:43-48`). **This is the real coupling:** nine flow-host record modules. None imports GraphScene (contract `devscene-flow-host-graphscene-outside-records`, `pyproject.toml:65-71`).
4. **Shared reports format.** Writer and reader share `records/run_reports.py:32-48`; `node_sessions.py` imports `REPORTING_OUTCOMES` too (`:96-101`).
5. **Paths.** `run_summary_path`, `run_reports_path` (`records/run_reports.py:51-56`); the artifact table repeats them (`unit-commit-lib.sh:649-655`).
6. **Drive end.** `commands/run_driver.py:359-364`: `observations.finish()`, then `commit_run_reports`. The summary is written by the engine session, not here (`plan_orchestration_instructions_autonomous.md:283-289`); moving it to the driver is #494's queued item.
7. **Usage to observations.** `host/node_sessions.py:323-342` builds `<seq> <node> <agent> <attempt> <outcome> <duration> <cost>`: the cut point for a trace event, lacking only an end time and a parent *(I)*.
8. **Manifest to analytics.** `node_sessions.py:259-265` writes what `run-analytics.sh:68-78` reads.
9. **Watcher to analytics.** `autonomous-watcher.sh:3871-3874`, `:4463-4510`, after every launch of every engine.

## 5. What a trace feed could read today

*(Inference, from §1–§4.)* Per session with time and cost: `run-analytics.json` → `sessions`, every engine, committed, with the §1.3 exceptions. Per node with result and attempt: `Launch` and `CallRun`, in process, pilot task runs only; nothing durable holds them. Per run: the ledger (not for docs runs), `.run` and `work_intervals`, the summary's phase lines (task only). Per review and gate: review indices and round files; `rounds` and `gate_logs`. Not recorded durably: function calls and durations; a node's start time with its `Launch`; the engine-session → sub-agent link beyond transcripts that do not survive a fresh runner (`run-analytics.sh:32-34`).

A file-reading exporter can build run → session spans with cost today, for every engine, but not node or function spans. A host-fed exporter can build node spans for pilot task runs only. Both readers parse DevScene formats, so both belong to the DevScene side, which hands a neutral TraceScene a neutral shape (framing, `_brief.md`).

## Proposed answer

For #621 questions 3 and 5:

1. **Stays in `devscene-flow-host` (collection).** `ClaudeExecutor` and `UsageSink`; `NodeSessions` (streams, manifest, pairing); `record_report`, the reports format and `REPORTING_OUTCOMES`; the `report` verb; the `Observations` event methods. Each records an event when the host witnesses it (§3; `finding_4.md`, *In scope*).
2. **Leaves (rendering and writing the summary).** The `write` verb, `host/run_summary.py` (424 lines), `summary_templates/task_run.md` (36), `records/task_run_phases.py` (506), `records/task_run_review.py` (211), `read_run_reports` with the three-state types, and part of `commands/run_summary.py` (211 lines, shared with `report`). Their four suites (1 579 lines) move with them. This is finding 4 route 1's set, and nothing else imports it (§4 seam 3). `devscene-run-summary` keeps `report`; the README sentence (`README.md:7`, `:309-313`) drops the `write` verb.
3. **The renderer's dependency on the flow host's records is fork 04's ruling.** The cheap route is a one-way import of `devscene_flow_host.records` (never `host` or `commands`), holdable by import-linter. Copying the readers duplicates about 700 lines and the ledger grammar. I recommend the import *(Inference)*. Since a neutral TraceScene must not take it, the renderer goes to the DevScene side (the bridge or a DevScene reporting package), never TraceScene.
4. **Shared helpers.** Move `one_line`, `replace_file` and the machine-path functions out of `host/` to a module the renderer may import; all are standard-library only, so the move costs nothing (§4 seam 2).
5. **Run analytics belongs to the bridge, not TraceScene.** `run-analytics.json` is DevScene's format (schema 4, node labels from DevScene's manifest, DevScene's gate lane; `run-analytics.sh:1-24`, `:68-78`, `:100-122`). Its reader, and any port of the script, go in the bridge; TraceScene receives only the neutral shape the bridge emits. Leave the script in place for the writer's extraction.
6. **Observations, digest and statistics stay for now.** They run as function nodes in phase rows the flow host sequences (`host/phases.py:87-101`) on pilot runs, and as engine-session steps otherwise; moving them moves graph steps and instruction text, not a command. Decide after the summary writer has moved *(Inference)*.
7. **A durable session/call record from collection, for pilot task runs.** `NodeSessions` should persist `SessionUsage` with its `Launch`, and `CallRun` with start and end times, each with the run id the watcher knows (`host/node_sessions.py:242-244`, `:323-342`). It covers only pilot task runs; engine sessions and non-pilot runs stay with run analytics. GraphScene changes, if any, are fork 02's.

Parties touched: **graphscene** none; **devscene-flow-host** loses the `write` path and four modules, keeps `report`, later gains a session/call record; **the bridge** gains the summary renderer (or a DevScene reporting package does, per fork 04), the `run-analytics.json` reader and later the analytics port; **tracescene** gains nothing DevScene-shaped and takes only the bridge's neutral feed; **scripts / plugin** — `run-summary.sh` launches the moved command, Override L names it, artifact kinds `run-summary` and `run-reports` unchanged.

## Follow-up branches

1. **`chore_run_reporting_helpers`** — Move `one_line`, `replace_file` and the machine-path functions out of `host/` to a module the renderer can import, with an import-linter contract. Waits on: the synthesis.
2. **`feat_run_summary_package`** — Move the `write` path, its template, two readers, `read_run_reports` and suites into the package fork 04 names, launched by `run-summary.sh` through `hr_flow_host_exec`. Waits on: 1, fork 04.
3. **`feat_run_summary_on_driver`** — #494's queued item: the completion check, the `D` flip and the summary write on the driver. Waits on: 2 (order confirmed by fork 05).
4. **`feat_session_call_record`** — Durable per-node record of `SessionUsage` with `Launch`, and `CallRun` with times and run id, for pilot task runs. Waits on: fork 02.
5. **`feat_run_analytics_port`** — Port `run-analytics.sh` into the bridge, keeping schema 4 and the watcher's call, and emit its sessions to TraceScene in the neutral shape. Waits on: 4, fork 04's TraceScene boundary.

## Dependencies on other forks

- **Fork 02**: whether node and call spans come from a GraphScene callback or the host's sinks. Assumed: the sinks suffice for node sessions; function calls need timing added.
- **Fork 04**: the writer's package, the one-way `records` import, the bridge's name. Assumed: the import is allowed and the bridge may hold the analytics reader.
- **Fork 05**: who commits the summary and the reports record, and the order of branches 2 and 3. Assumed: `run-summary` and `run-reports` keep their paths.
- **Fork 03**: fields a standard wants that no record here holds. Assumed: run, session and agent spans with cost and time come first.

## Open questions

1. Should observations and the digest leave with the summary? They are rendering but run as graph steps on pilot runs.
2. Is losing node streams, the manifest, work intervals and gate logs at a job's end acceptable for a trace feed, and is losing a killed or timed-out launch's sessions acceptable? A real remote run would show it.
3. Studio reads no run record as of `7a4b15b`, so it is a future reader, not a constraint on the move; if it is to read the analytics later, it should read the bridge's output.
4. Should the reports format live in one module both packages import, or the reader carry its own copy of `REPORTING_OUTCOMES`? Depends on fork 04.
5. Should user-review and docs runs get a run summary section, and does the summary stay task-only until #494's *Not this branch's work* item on the other engines lands?

## Fork verdict

Records differ by engine and route. A pilot task run leaves the ledger, the run reports record, the run summary, observations, the digest, statistics and `run-analytics.json` on the branch. A non-pilot task run leaves the same set, written by the engine session. A user-review run leaves the ledger, observations, the digest, updated statistics and analytics, with no summary or reports record. A docs run leaves only its checklist and analytics. Only `run-analytics.json` holds across all of them, and it misses a launch that a stall kill, push refusal or job timeout ends. The summary's `write` path has a clean edge (four modules and part of the command, four suites) and can leave the flow host as finding 4 route 1 described; its one coupling is nine record modules, fork 04's ruling. Collection is split between the in-process sinks (pilot task node sessions only) and DevScene-format bash analytics (every session), so both feeds belong in the bridge and TraceScene gets a neutral shape. I am confident of the inventory and seams; the survival exceptions on a killed or timed-out job are reasoned from code, not seen on a run.

## Review response

- MF1 — applied: Proposed answer 5, *Parties touched*, §5 and follow-up 5 put the `run-analytics.json` reader and port in the bridge; TraceScene takes only the bridge's neutral shape.
- MF2 — applied: new §1.0 states records per engine and route; the verdict is restated per engine, with only `run-analytics.json` across all three (checked `docs_orchestration_instructions_autonomous.md:25`, `:59`; user-review keeps a ledger, `autonomous_pause_and_ledger.md:100-102`).
- SF1 — applied: cites changed to `harness-run-lib.sh:6323-6340` and `devscene-run.yml:1079-1087`, *(I)* dropped; side stores cited to `:6326-6329`, `:6343-6345` and the side-store path functions.
- SF2 — applied: "unless" notes on run analytics (`autonomous-watcher.sh:4466-4474`, `devscene-run.yml:1023-1025`), the reports record (kill and stall reset, `harness-run-lib.sh:4636`) and observations; the verdict is qualified.
- SF3 — applied: §1.0 table by engine and pilot (`schemas/devscene.config.schema.json:373-376`, `autonomous-watcher.sh:3932-3937`); §1.1 heading, §2, §5, Proposed answer 7 and follow-up 4 say pilot task runs only.
- SF4 — applied after checking: Studio at `/Users/daniel/Work/devscenestudio`, `7a4b15b`, has no reader in `src/` or `tests/`; Studio cells removed, Open question 3 closed as a future reader.
- SF5 — applied: §1.3 rows for job status and GitHub state, §1.2 row for `PAUSE_PROGRESS.md`.
- SF6 — applied: `replace_file` named in Proposed answer 4 and follow-up 1; both helper modules checked as standard-library only.
- NtH1 — applied: cite widened to `host/observations.py:250-409`.
- NtH2 — applied: Proposed answer 2 gives per-file line counts and says `commands/run_summary.py` moves only in part.
- NtH3 — applied in part: §3's table and §5 tightened; the added per-engine content keeps the file near the upper bound.
