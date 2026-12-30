# TraceScene research — The branch record

**Who reads this:** the maintainer settling #621's fourth question, and the planning sessions of the follow-up branches that move the run summary writer and put the Done summary on the run driver (#504 → **Done summary on the driver (`D`)**). **It owns:** how the run summary, the run reports record, the run analytics records and the run logs reach the branch today, for every way a run ends, on both launch routes and for every engine; and, once the writer has left `devscene-flow-host`, which party commits each record, when in the run, under which artifact kind, with what survival guarantee, and in what order the follow-ups land. **It does not own:** what the bridge and `tracescene` are named, hold and may import (fork 04); the inventory of every record (fork 01); what GraphScene emits (fork 02); trace formats (fork 03).

## How this was researched

Date: 2026-12-15, branch `chore_tracescene_research` at `b0917748`. In revision, one web source, retrieved the same day: GitHub's workflow-cancellation reference, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation (step 4).

Route: #621, #494, #504, the brief and every file cited inline. Two files are not cited below: `docs/run-phases-graph-research/README.md` → §4 and §12, and finding 4 of the `feat_run_summary_file` architecture review (`harness-runs/architecture_branch_reviews/feat_run_summary_file_arch_review/finding_4.md`).

`scripts/` and `cli/templates/scripts/` hold byte-identical copies of every script cited (`diff -q` printed nothing for all eight), so citations name `scripts/`. Flow-host paths drop the `devscene-flow-host/src/devscene_flow_host/` prefix. Nothing was run.

Statements are **Documented** (a cited source says it), **Inference** (this fork's conclusion) or **Unverified**. An unlabelled sentence carrying a citation is Documented.

Searches that found nothing:
- No file under `scripts/` or `.github/` names `run_summaries` apart from the wrapper, its library and `run-summary.sh`. The watcher's notifications and `remote-run.sh`'s completion comment do not name the summary file.
- This repository's `.github/workflows/` holds no run workflow; the job route is the template `cli/templates/github/workflows/devscene-run.yml`.
- No artifact kind commits a run log, a stream or `test_run_logs/`.
- `scripts/autonomous-watcher.sh` sets no `trap` outside comments.

## 1. What reaches the branch today

### 1.1 The records

| Record | Path under `<stateDir>` | Written by | Committed by, kind | When | On origin by |
|---|---|---|---|---|---|
| Run summary | `run_summaries/<branch>.md` | `devscene-run-summary write` (`commands/run_summary.py:123-140`), run by the task engine session | the session, `--artifact run-summary --push` (`plugin/instructions/plan_orchestration_instructions_autonomous.md:289`) | after the `D` flip, as the run's last commit (`:338`) | the same call |
| Run reports record | `run_summaries/<branch>_reports.json` | `host/run_reports.py` → `record_report` (`:66-99`), from the driver's `NodeSessions` (`host/node_sessions.py:345-365`) or the session's `report` verb | the driver at drive end (`commands/run_driver.py:359-365`), or the session (`plugin/instructions/run_reports.md:28-29`); `--artifact run-reports` | every drive end; after each session-side reviewer return | `push=True` (`host/run_reports.py:115`) |
| Run analytics | `run_analytics/<branch>/run-analytics.{json,md}` | `scripts/run-analytics.sh` (`:1-13`) | the watcher, by plumbing (`scripts/autonomous-watcher.sh:4492-4503`), subject `chore: Record run analytics for <branch>` (`:1441`) | after every launch, before classification (`:3874`) | the watcher's push locally (`:4505-4508`); `Push the branch` in a job |
| Run log, stream, node-session manifest | `autonomous_logs/<branch>.log`, `.stream.jsonl`, `<branch>.planning/` | the watcher and the driver | never (`.gitignore:44-45`) | — | the job's `harness-state` artifact carries `run.log` (`scripts/lib/harness-run-lib.sh:6330`) |
| Gate round logs | `test_run_logs/<branch>/` | the gate worker | never (`.gitignore:90-91`: "it carries machine paths") | — | their timings reach the branch inside run analytics (`docs/watcher.md:256`) |

The wrapper declares every artifact kind's subject and path set in one table. The `run-reports` and `run-summary` rows are at `scripts/lib/unit-commit-lib.sh:649-656`. `run-summary` stages only `run_summaries/<branch>.md`.

### 1.2 The task engine's close (Override L)

The session runs Override L "after canonical-doc `### 1.8`'s completion check has passed and `D` is flipped" (`plan_orchestration_instructions_autonomous.md:285`):

1. `--artifact run-reports --push`, for a record an earlier refused commit left dirty (`:287`).
2. `run-summary.sh write <branch>` (`:288`). The verb reads the phases, the review facts and the reports record, then renders the `## Task run` section and appends it once (`commands/run_summary.py:4-9`). `run-summary.sh` hands off to the flow host through `hr_flow_host_exec` (`scripts/run-summary.sh:55-60`).
3. `--artifact run-summary --push`, "best-effort, never a gate"; a failure is logged and named in the Done summary (`:289`).
4. The Done summary is the printed section plus what only the session witnessed: uncollected gate runs and the dev-server teardown (`:290-293`). A failed write falls back to prose (`:296`).

The append is idempotent by heading: a file already holding a `## Task run` line returns `unchanged` (`host/run_summary.py:9-11`, `:386-398`). Neither the verb nor the module commits (`commands/run_summary.py:25-27`; `host/run_summary.py:18-19`).

### 1.3 The run driver's close

The driver serves only the task engine. `PHASE_TABLES` has one key, `"task"` (`host/phases.py:87-102`), and the watcher turns the driver off for any other engine (`scripts/autonomous-watcher.sh:3935-3936`). The table ends at `Dc`; `E`, `Dd` and `D` "hand off to the engine session" (`host/phases.py:13-15`).

**Drive end.** At every drive end, "a park and a hand-off included", the command:
1. runs `Observations.finish`, which commits the observations file;
2. then runs `commit_run_reports` (`commands/run_driver.py:31-34`, `:359-365`).

`commit_run_reports` commits only when the record differs from `HEAD`. On a refusal it puts the record back to its `HEAD` bytes and returns one `run-reports: not committed — ` line. It never raises (`host/run_reports.py:14-22`, `:102-124`). **Inference:** on the driver path a refused commit therefore discards that drive's recorded returns. The session path is different: there a refused commit leaves the record dirty for the next `run-reports` commit (`run_reports.md:30`). The wrapper keeps the record and the observations file out of every unit commit while a drive runs (`scripts/commit-on-branch.sh:336-342`).

**The statistics row is the pattern.** `write` dispatches; `commit` is a function node flagged `"atomicWithPredecessor": true`, "so no pause leaves the file uncommitted between the two". Its `not_committed` outcome routes to `tick`, which flips the entry alone (`scripts/flows/task_branch_statistics.graph.json:3`, `:55-69`). The commit is `--artifact statistics --flip Ds --push` with a ref-lock retry (`host/statistics_step.py:205-212`). The wrapper accepts `--flip` with every artifact kind except `ledger`, `ledger-flip` and `graph-hash` (`scripts/commit-on-branch.sh:673-676`), so `run-summary` already takes it. A flip lands "in the same commit, so a phase's closing work and its ledger tick land together or not at all" (`:304-305`).

### 1.4 The watcher after every launch

In `spawn_engine`'s subshell, after the driver and any engine session, the watcher:
1. writes the `stop` work event;
2. calls `record_run_analytics`;
3. classifies the exit (`scripts/autonomous-watcher.sh:3866-3879`).

`record_run_analytics` runs `run-analytics.sh` over the run's stream, commits each file by plumbing, and pushes once, outside a job (`:4463-4511`). It always returns 0 (`:4434-4438`). It records nothing when the stall watchdog or the push-refusal pass owns the teardown (`:4467-4474`). A killed session "is recorded, as incomplete, only once a later session follows it in the stream" (`docs/watcher.md:260`).

### 1.5 The remote job

The job runs the same watcher in `job` mode (`devscene-run.yml:1023-1033`). There `record_run_analytics` commits but does not push (`scripts/autonomous-watcher.sh:4457-4459`). The `Push the branch` step, under `always()`, pushes every commit the job made (`devscene-run.yml:1044-1073`). The state bundle carries:
- `status.json` and the clarification directory;
- `PAUSE_PROGRESS.md` and the walker state;
- `run.log`;
- the planning drafts (`scripts/lib/harness-run-lib.sh:6323-6340`).

It carries nothing under `run_summaries/` or `run_analytics/`, it is never committed (`:6346`), and it expires (`docs/remote-execution.md` → `**The bundle expires.**`).

**A cancelled or step-timed-out job.**
- The workflow says the step's cancellation or timeout "kills the watcher with its session" (`devscene-run.yml:1035-1037`).
- GitHub's cancellation sends `SIGINT` to the step's entry process. It sends `SIGTERM` after 7 500 ms, and 2 500 ms later "the runner kills the process tree" (GitHub reference above, step 4).
- The driver is a grandchild started through `hr_flow_host_exec` inside `$( … )` (`scripts/autonomous-watcher.sh:4127-4128`), and the watcher sets no trap.
- **Inference:** the driver's `finally` cannot be relied on in that case. Its `commit_run_reports` also pushes, which is unlikely to finish within 10 s.

The ordinary time limit ends differently: as a clean `stopped: budget`, because `HARNESS_JOB_DEADLINE_EPOCH` is the job start plus the step timeout (`host/time_budget.py:4-7`). In that case the `finally` runs. Only a dispatch that overruns its estimate, or a stop inside an exempt call (`:25`), meets the step-timeout kill (`devscene-run.yml:359-360`).

### 1.6 How each ending leaves the records

`restore-run-copy.sh` leaves `<stateDir>/` alone, tracked or not (`scripts/restore-run-copy.sh:2-5`, `:30-34`).

| Run ends by | Summary | Reports record | Analytics |
|---|---|---|---|
| `completed` (session close) | committed after the `D` tick (§1.2) | committed by Override L step 1 | committed after the session |
| driver `park`, `pause`, `budget`, `undelivered`, `stop`, `kill-switch` (`commands/run_driver.py:14-18`), or a fault | not written | committed at drive end; a refusal reverts it and loses the drive's entries (§1.3) | committed after the launch |
| engine session park or pause | not written | a refusal leaves it dirty for the next commit (`run_reports.md:30`) | committed after the session |
| stall-watchdog kill (`kill -9`, `scripts/autonomous-watcher.sh:5377-5383`) | not written | dirty; survives the restore; committed by the next drive end (**Inference**) | recorded incomplete after the next session |
| refused push (local) | a summary commit can land with its push refused | as committed | not recorded: the push-refusal pass owns the teardown (`:4471-4474`), and the run is `failed` (`docs/watcher.md:17`) |
| job cancelled or step-timed-out | not written | lost if dirty (§1.5, **Inference**) | the session is lost (`docs/watcher.md:264`) |

On a job, a refused push is retried by `Push the branch` under `always()` (`devscene-run.yml:1044-1073`).

### 1.7 The other engines

- **User-review engine.** No driver. Its Done summary is session prose (`plugin/instructions/user_review_fixes_instructions_autonomous.md:108-110`), after `R5` as "the last ledger action" (`:162`). #504 → **Phase D (`R5`)** says it "writes #494's per-run file, as the task engine's does", after `R5` is split.
- **Docs engine.** No flow-progress ledger: "the committed checkboxes are the ledger" (`plugin/instructions/docs_orchestration_instructions_autonomous.md:25`, `:59`). It writes no summary.
- **The reports record is per branch.** Its reporters are the plan writer, `branch-reviewer` and `skeptic-reviewer` (`records/run_reports.py:36-43`), and the file is `<branch>_reports.json`.

## 2. Gaps the move must not keep

1. **Tick before summary.** A refused summary commit is logged and not retried (`plan_orchestration_instructions_autonomous.md:289`). A session that dies after the flip with exit 0 leaves a finished ledger, which the watcher reads as `completed` ("A zero exit with no stall, pause or park signal is not yet `completed`: the watcher then reads the run's ledger", `docs/watcher.md:17`). Nothing launches again. **Inference** for a non-zero exit, whose classification this fork did not walk.
2. **Reports-record loss.** On the driver path a refused drive-end commit discards the drive's entries (§1.3). On the job route a cancelled or step-timed-out job loses a dirty record (§1.5). **Inference.**
3. **The summary can disagree with the record.** `--artifact run-summary` stages only the `.md` file, so today the drive-end reports commit lands after any summary rendered from the same dirty record. If that commit is refused, the committed summary cites returns the committed record does not hold. **Inference.**
4. **No last-launch figures.** The summary is written inside a launch, and that launch's analytics are recorded after it ends (`scripts/autonomous-watcher.sh:3874`). **Inference.**
5. **A section is written once.** Because of the heading guard (§1.2), a section written on a park would block the final one. **Inference.**
6. **Two witnessed lines lose their witness.** With no engine session after `next: done`, nothing witnesses uncollected gate runs or the dev-server teardown. The teardown line is empty on a headless run, which skips QA (#504 → **Headless QA skip**). **Inference.**

## 3. After the writer leaves the flow host

### 3.1 The rule: the party that owns the walk commits, and the bridge commits nothing

Every agent-side and driver-side commit goes through the main checkout's wrapper. The watcher's are plumbing (`docs/watcher.md:266`); the claim for the rest is **Inference** from §1. The wrapper's return block, ref-lock exit and put-back handling live in `host/commit_points.py` and `host/run_reports.py`. Today's writer already commits nothing (`commands/run_summary.py:25-27`).

**Proposal (Inference).** The bridge renders and writes files and never commits or pushes. Each record is committed by the party that already owns that point:
- the driver, for anything tied to a ledger entry or a drive;
- the watcher, for anything computable only after a launch;
- the engine session, only until its flow moves to the driver.

Reason: a commit path in the bridge would copy the wrapper handling and need the flow host's `commit_points`. The seam is a command line, the same shape as the wrapper call (`host/commit_points.py:7-13`). The flow host imports nothing from the bridge.

### 3.2 The run summary: a `D` row, one commit with its tick

**Proposal.** Add a `task_done` graph and a row owning `D` to `PHASE_TABLES["task"]`, built like the statistics row:

| Node | Effect | Edges | On a re-run |
|---|---|---|---|
| `check_complete` | §1.8's predicate over the committed ledger and live config (`autonomous_pause_and_ledger.md:451-468`); a failure parks naming the open entries | pass → `commit_reports` | reads only |
| `commit_reports` | `commit_run_reports` (`host/run_reports.py:102-124`), moved before the summary | always → `write_summary`; a refusal is narrated | nothing to commit |
| `write_summary` | the bridge's `write` verb as a child process | written or unchanged → `commit_summary`; failed → `tick_done` | `unchanged` |
| `commit_summary`, `atomicWithPredecessor` | `--artifact run-summary --flip D --push` | `committed` → end; `not_committed` → `tick_done`; `error` → `<ask>` | wrapper exit 3 |
| `tick_done` | flip-alone `D` | → end | `[x]` already |

- **One commit with the tick.** `--flip D` closes gap 1: the file and the tick land together or not at all (`scripts/commit-on-branch.sh:304-305`). #504 → **Done summary on the driver** asks for exactly this: "the `D` flip with the run summary file in one commit".
- **Reports first.** `commit_reports` runs before the render, which closes gap 3. On success the summary reads a committed record. On a refusal the record is reverted to `HEAD` before the render, so the summary still matches what is committed. The drive-end `commit_run_reports` then finds nothing to commit. **Inference.**
  - *Alternative:* widen the `run-summary` kind to stage both files, which makes one commit of the record, the summary and the tick. It costs a wrapper change and the refusal case reverts both files.
- **The flag.** `atomicWithPredecessor` on `commit_summary` keeps PAUSE and the boundary time check off the gap between the write and its commit, as the statistics `commit` does. The flag is live GraphScene schema, so it is reused, not added.
- **Ticking when the summary fails.** `not_committed → tick_done` matters: without it, a refused commit leaves `D` open, and the driver picks it again. That is `host/engine_run.py:53-55`'s step-8 fault. Ticking on a failed write or commit follows Override L's "never a gate" (`plan_orchestration_instructions_autonomous.md:289`) and #504 → **Phase D, the tail** ("written, nothing to write, or failed and logged").
- **Resume.** The restore leaves `<stateDir>/` alone, so a drive killed after `write_summary` re-runs to `unchanged` and commits. **Inference.**
- **After the row.** `next: done` follows (`host/engine_run.py:56-57`). The watcher runs no engine session (`scripts/autonomous-watcher.sh:4091-4092`), records analytics, and classifies `completed`.
- **Refused push.** The commit stands locally, and the push-refusal pass fails the run (§1.6). On a job, `Push the branch` retries. **Inference.**
- **Gap 4.** The summary carries no cost or time figures. At most it names the analytics record's path. Carrying them would need a watcher-side step after `record_run_analytics`, which splits the summary from its tick. **Inference.**
- **Gap 6.** The uncollected gate runs can come from the gate lane (`host/gate_rounds.py`); the teardown line drops on headless runs. **Inference.**

### 3.3 The run reports record: collection, still the driver's commit

Recording a return is the executor observing a launch, so it stays in the flow host. That is finding 4's "in scope: the `report` route".

**Proposal (Inference) for gap 2.** Commit the record at each review row's end as well as at drive end. One `commit_reports` node, flagged `atomicWithPredecessor`, after the B and C2 rows' review commits narrows the loss to a single row: a refusal, or a cancelled job, then loses at most that row's returns. A bundle copy was considered and dropped. Under the bundle's restore rule a committed copy always wins (`docs/remote-execution.md` → `**Central state.**`), and a dirty record is newer than its committed copy by construction. Any other rule would need a tip check the bundle does not record. What remains is labelled, not fixed: the summary's "owed after merge" section already reads "not reported" when no return reached the record (#494 → *Decided*).

### 3.4 Run analytics: the watcher keeps the commit

Whether `run-analytics.sh` and its `jq` libraries move into the bridge is fork 04's question. The commit site stays the watcher's, for three reasons:
- the stream is complete only after the launch exits (`scripts/autonomous-watcher.sh:3871-3874`);
- parks, pauses and faults reach no ledger node;
- a killed session is recorded only from a later one (`docs/watcher.md:260`).

#504 → *Not in scope here* says the same: "run analytics after each session … stay in the outer loop". If the recorder becomes the bridge's console script, the watcher launches it through `hr_flow_host_exec` (`:4127-4128`). **Inference.**

### 3.5 The trace feed: derived from the branch, nothing new committed

**Proposal (Inference).** The trace export commits nothing. The committed analytics record already carries, per session, its `kind`, its `node` as `<seq>-<node>`, cost, tokens and timing, plus the work intervals (`docs/watcher.md:256-258`). The ledger, the reports record and the summary sit beside it.

The reader of these DevScene records belongs in the bridge. `tracescene` receives a neutral feed and never reads DevScene's files.

The scenes never use one another (`_brief.md` → `## Framing given by the maintainer`). So any mapping of GraphScene's walk data (node names, `<seq>-<node>`) into trace spans is also the bridge's; `tracescene` sees only its own neutral shapes. Reasons:
- the branch survives both routes (§1.5) and needs no server, which serves the brief's shape (a), local and file-backed;
- a trace store on the runner would die with the runner;
- a committed trace file would duplicate the analytics record.

Session-level detail is the floor. Tool calls and walk passages live only in the machine-local stream and walk state. If forks 02 and 03 need them durable, the cheapest route is to fold them into the analytics record.

**Hosted shapes (Inference).** The brief keeps shape (b), a TraceScene the adopter self-hosts, and shape (c), one the maintainer hosts, open (`_brief.md` → **Hosting is not ruled out**). Neither changes what is committed. Each adds a send step: the bridge's exporter posts the committed records to the server's ingestion endpoint.
- **When.** After the watcher's analytics commit, or at the job's end, once the record holds the last launch.
- **What it needs.** A credential in the watcher's or the job's environment.
- **Failure.** Best-effort like the analytics commit (`scripts/autonomous-watcher.sh:4434-4438`). A failed send never changes a run's status, and the committed records stay the source for a re-send.

### 3.6 Logs stay off the branch

Logs carry machine paths (`.gitignore:88-91`), and every committed record is scrubbed of them first (`host/run_summary.py:11-14`; `host/run_reports.py:9-10`). **Proposal:** keep logs off the branch. Their durable form is the analytics record and the summary. #621's "run logs … committed on the branch" is answered by: their digest is, the logs are not. **Inference.**

### 3.7 The other engines

- **User-review engine.** When `R5` moves to the driver, its last row mirrors §3.2 with `--flip <terminal entry>`. Three things change:
  - the heading guard keys on the section's own heading, `## User-review round <n>`;
  - the template and readers gain the round's sources;
  - the reports record becomes per run, or the round reads only its own returns.
- **Docs engine.** It has no terminal entry. Its graph, when it moves to the driver (#504 → **Docs catalog run**), ends with `write_summary` and then `commit_summary` as `--artifact run-summary`, with no `--flip`. Run after the `INDEX` commit, a re-run's `unchanged` makes the retry safe. **Inference.**

## 4. Ordering against #494's queued work

#494 → *Not this branch's work* and #504 → **Done summary on the driver** queue:
- the completion check, the `D` flip and the Done summary on the driver;
- `next: done`;
- the `completed` notification naming the file;
- `branch-status` reading the owed sections;
- the remote completion comment;
- the `Observations._put_back_committed` gap.

| Order | Cost | Risk |
|---|---|---|
| A. Move the writer first, then build the `D` row against the bridge's command | finding 4 → *Fix* route 1 already itemises the move; the `D` row is built once | the bridge's shipping cost (fork 04) is paid first |
| B. Build the `D` row in-process, then move the writer | `write_summary` and its suite are built twice | — |

**Proposal: A** (**Inference**). `run-summary.sh` keeps both verbs and routes `write` to the bridge and `report` to the flow host. The plugin quotes both literally (`plan_orchestration_instructions_autonomous.md:288`; `run_reports.md:28`), so no plugin file changes.

## Proposed answer

| Record | Writes | Commits | When | Kind | Survives park / pause / fail / kill |
|---|---|---|---|---|---|
| Run summary, task | bridge (`write`) | flow host, `D` row | last row; reports committed first | `run-summary --flip D --push`, `atomicWithPredecessor`, `not_committed → tick_done` | written only on completion; the tick and the file land together; a re-drive retries |
| Run summary, user-review | bridge | flow host, last `R5` row | the round's last step | `run-summary --flip <terminal> --push` | as above |
| Run summary, docs | bridge | flow host, docs graph | after `INDEX` | `run-summary --push` | the retry is safe (`unchanged`) |
| Run reports record | flow host | flow host | after each review row, and at drive end | `run-reports --push` | loses at most one row's returns on a refusal or a cancelled job |
| Run analytics | `run-analytics.sh` (its home per fork 04) | watcher, plumbing | after every launch | `chore: Record run analytics for <branch>` | yes, except a killed job's session and a push-refusal teardown |
| Trace export | bridge reads DevScene records; `tracescene` gets a neutral feed | nothing | after the fact; a send to a self-hosted or maintainer-hosted TraceScene, if any, after the analytics commit | — | re-derived or re-sent from the records |
| Logs | watcher, driver, gate worker | never | — | — | machine-local; `run.log` in a job's artifact |

What changes in each party:
- **graphscene:** nothing. The `D` row reuses function nodes and `atomicWithPredecessor`.
- **devscene-flow-host:**
  - gains the `task_done` graph, its callables and its row, and the per-row `commit_reports` nodes;
  - loses the summary-only modules (the `write` verb, `host/run_summary.py`, the template, and `records/task_run_phases.py`, `records/task_run_review.py`);
  - keeps `report`, `record_report`, `commit_run_reports` and §1.8.
- **Bridge:** gains the `write` verb, which commits nothing, and the DevScene-records reader for the trace export.
- **tracescene:** nothing for the branch record.
- **Scripts:**
  - `run-summary.sh` routes each verb to its package;
  - the watcher's `completed` notification names the file;
  - an optional send step after `record_run_analytics`.
- **Plugin:** Override L steps 2–4 and commit point 21 retire once the `D` row lands.
- **CLI:** ships the bridge (fork 04).

## Follow-up branches

1. `chore_devscene_trace_bridge_package` (name per fork 04). Create the bridge and move the summary `write` path into it, with `run-summary.sh` routing each verb. Waits on this research.
2. `feat_done_summary_driver` (#504's **Done summary on the driver (`D`)**). Add the `task_done` row: `check_complete`, `commit_reports`, `write_summary`, then `commit_summary` with `--flip D`, flagged `atomicWithPredecessor`, with `not_committed → tick_done`. Also `next: done`, the `completed` notification naming the file, and the `Observations._put_back_committed` fix. Waits on 1.
3. `feat_run_reports_row_commit`. Commit the reports record at the end of the B and C2 rows as well as at drive end. Waits on nothing; it can ride with 2.
4. `feat_run_summary_status`. Make `/devscene:branch-status` read the owed sections, and make the remote completion comment carry or link the file. Waits on 2.
5. `feat_user_review_phase_d_driver` (#504's **Phase D (`R5`)**). Add a per-round section with its own heading guard and the round's own reports. Waits on 2.
6. `feat_docs_catalog_driver` (#504's **Docs catalog run**). End the docs graph with a docs section. Waits on 2.
7. `feat_trace_export_from_branch`. Build the bridge's exporter over the committed records, writing to a file or sending to a self-hosted endpoint. Waits on 1 and on forks 02–04.

## Dependencies on other forks

- **Fork 01:** assumes `record_report` and `commit_run_reports` are collection, and that the `write` path and the analytics rendering are writing.
- **Fork 02:** assumes no GraphScene event is needed for the branch record. If walk-level emission must be durable, §3.5's answer is to fold it into the analytics record. The bridge, not `tracescene`, would then map it into spans.
- **Fork 04:** assumes a bridge launched by `hr_flow_host_exec` that may read the flow host's `records`, with no import in the other direction. A third reporting package would take the bridge's place in every row.
- **Fork 03:** assumes an after-the-fact exporter over files, or a send to a self-hosted ingestion endpoint, is an acceptable feed.

## Open questions

- Should the summary carry the run's cost and wall time? If so, it needs a second, watcher-written section.
- Should the reports record become per run before the user-review section is built?
- Real-run checks owed:
  - a drive killed between `write_summary` and `commit_summary`, then re-driven;
  - the first `next: done` launch;
  - a summary commit whose push is refused.

## Fork verdict

Today the summary is committed by the engine session after a separate `D` tick, the reports record at every drive end, and the analytics by the watcher after every launch. Logs never reach the branch, and on the job route the branch is the only durable home of all three records. A cancelled or step-timed-out job kills the driver before its `finally` can be relied on; a budget stop does not. The move needs no new commit owner. The driver commits the reports record and then the summary, the summary with its `D` tick in one commit flagged `atomicWithPredecessor`, and a refused commit still ticks. The watcher keeps the analytics commit. The bridge reads DevScene's records for a trace feed that commits nothing, and it can send them to a self-hosted TraceScene. Moving the writer before #504's **Done summary on the driver** builds the `D` row once. Confidence is high on today's behaviour and medium on the proposals, which no run has exercised.

## Review response

- MF1 — applied. §1.5 now cites the workflow comment (`devscene-run.yml:1035-1037`) and GitHub's cancellation steps. It states, as Inference, that the driver's `finally` cannot be relied on, and separates the clean `budget` stop (`time_budget.py:4-7`, `:25`). The point is removed from Open questions and the verdict.
- MF2 — applied. Confirmed `task_branch_statistics.graph.json:3`, `:55-69` and the step-8 fault (`engine_run.py:53-55`). `commit_summary` is flagged `atomicWithPredecessor` and has `not_committed → tick_done`, and the graphscene line now says the flag is reused.
- MF3 — applied. Confirmed `unit-commit-lib.sh:653-656`. The order is stated as gap 3, and the `D` row commits the reports record before rendering (`commit_reports`). Widening the kind is named as the alternative.
- SF1 — applied. §1.3, the §1.6 table and gap 2 say that a driver-side refusal reverts the record and loses the drive's entries; the dirty-record carry is limited to the session path.
- SF2 — applied. The bundle proposal is dropped, with the reason; a per-row commit (follow-up 3) narrows the loss instead.
- SF3 — applied. A refused-push row is in §1.6 and §3.2, and real-run checks name it.
- SF4 — applied. The DevScene-records reader is pinned in the bridge, and `tracescene` gets a neutral feed (§3.5, Proposed answer).
- SF5 — applied. Every line ref is corrected, the wrapper sentence is relabelled Inference with `docs/watcher.md:266`, and gap 6 cites `host/gate_rounds.py` alone.
- SF6 — applied in part. The Route paragraph, §1.7, §3.7 and §4 are cut, and "By party" is condensed into one short list rather than cut, since the brief's `## Proposed answer` rule asks for each party's changes. §1.1 and §1.6 stay two tables, because they answer different questions (where a record goes; what each ending leaves).
- NtH1 — applied. `kill-switch` is added.
- NtH2 — applied. The `docs/watcher.md:17` clause is quoted, and the non-zero-exit case is labelled Inference.
- NtH3 — applied. Follow-up 2 carries the flag and the edge.
