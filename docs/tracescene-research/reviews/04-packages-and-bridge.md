# Review — 04-packages-and-bridge.md
verdict: FAIL
Checks run 2026-12-15: 41 repository citations checked, 4 fetches (every web claim in the file), 14 searches (grep / gh issue view 621, 494), 9 hard cases walked.

## Must Fix

**MF1. The bridge is said to import `records` plus "three host helpers", but the proposed `report` verb pulls in the run machinery and GraphScene.**
Claim: §4.3 ("the bridge should not import the flow host's `host` layer beyond three helpers"), §4.1 ("graphscene only through the host's values"), Proposed answer 2 ("its `records` and three `host` helpers, narrowed by an AST boundary test"). §3 also makes the bridge own `devscene-run-summary` with `report` as "a thin command over … `host/run_reports.py` → `record_report`".
Evidence: `commands/run_summary.py:42` imports `host.run_reports.record_report`. `host/run_reports.py:36-48` imports `host.commit_points` and `host.observations`. `host/commit_points.py:79` imports `host.run_control`, and `host/run_control.py:48` has `from graphscene import Call, Dispatch, ExecutionLimits`. So the bridge's own command would load `commit_points`, `run_control` and `graphscene`, and the AST boundary test the fork proposes would refuse that command.
Change: pick one of these and carry it through §3, §4.3, the Proposed answer and the verdict. (i) Keep `devscene-run-summary report` in the flow host and give the bridge its own console script. The `run-summary.sh` dispatch then changes, which is a wrapper edit, and no plugin literal changes: the fork's own §3 last sentence allows this. (ii) Let the bridge import `host.run_reports` and say so, with its transitive imports and GraphScene in its allowed set. Either way, take "clean cut … three small helpers" out of the verdict for the command as a whole.

**MF2. The case for A over C rests on a wrong fact.**
Claim: §3, "The summary and the trace feed read the same records: the ledger, the run reports, the node-session manifest."
Evidence: `host/run_summary.py`, `records/task_run_phases.py` and `records/task_run_review.py` contain no `node_sessions`, `node-sessions`, `SessionUsage` or `stream` (grep finds nothing). The summary reads the ledger, branch artifacts, round files, test-fix plans, unit commits, `git` and the run-reports record (`task_run_phases.py:55-108`, `run_summary.py:41-49`). The trace feed's inputs do not exist yet, and the fork leaves them to forks 01 and 02 (§5).
Change: restate the overlap as the ledger and the run-reports record, labelled Inference for the feed's side. Then re-weigh A against C on that smaller overlap, together with SF3. If A still wins, say why from evidence other than shared reads.

## Should Fix

**SF1. "A one-constant change" understates syncing the environment from the bridge's project.**
Evidence: `FLOW_HOST_PROJECT` / `HR_FLOW_HOST_PROJECT` is the `--project` of both `uv sync` (`harness-run-lib.sh:7159`) and `uv run` in `hr_flow_host_exec` (`:7233-7237`). The run driver (`HR_FLOW_HOST_DRIVER`) and `flow-walker.sh` run through it. After the switch, the walker and the run driver provision and run from the bridge's lock. A stale bridge or `tracescene` lock under `--frozen` would then stop every run, not only the summary and the trace.
Change: name this cost in §6 and in Open question 2. Weigh it against a uv workspace root and against syncing both projects. Drop "one-constant" or label it as the textual edit only.

**SF2. §6's cost table is incomplete.**
Evidence:
- `cli/templates/scripts/flow-walker.sh:224` checks the same `HR_FLOW_HOST_*` mirror names as `run-summary.sh:50`, including `HR_FLOW_HOST_GRAPHSCENE`.
- `cli/src/generators/flowHostPackages.ts:84` loops over `FLOW_HOST_PACKAGES`.
- The prose that names the flow host as the owner of `devscene-run-summary` also changes on the move: `run-summary.sh:4-5`, `cli/test/run-summary-script.test.mjs:2` and `:11`, `docs/watcher.md:70`, `cli/templates/scripts/README.md`.
- The self-adopted `scripts/` copies need a re-render.
Change: add these rows to the table. `flow-walker.sh` is a second non-generic shell check, so add it to the "generalise once" paragraph.

**SF3. A versus C leaves out C's main advantage and finding 4's own route.**
Evidence: under §4.1 the bridge depends on `tracescene`. Every DevScene run's summary, which no adopter can opt out of, would then ship with TraceScene. After follow-up 7 it would also wait on an external TraceScene release. `finding_4.md:27` (route 1) proposed exactly C (`devscene-run-summary/`), and the fork does not cite it as a precedent.
Change: add this coupling to C's "for" column and to A's cost. Cite `finding_4.md:27`. State the condition under which A still wins, for example the bridge's `tracescene` import kept to an optional extra.

**SF4. Coverage: only the task engine is placed.**
Evidence: #494 → `## Not this branch's work` queues "The user-review engine's and the docs engine's sections". The fork does not say whether they go in the bridge, or under what module layout beside `records/task_run_*`. For the trace feed, engine sessions are launched by the watcher, not the flow host (§7 says this for analytics only). The feed's design (§5, follow-up 4) reads only flow-host files, so on both launch routes the engine sessions are missing from the trace.
Change: state the home of the user-review and docs summary sections. State whether the trace feed covers watcher-launched engine sessions, and from which file.

**SF5. Hard cases: the trace feed runs "after each drive", and a killed drive has no "after".**
Evidence: §5 recommends post-drive files, and follow-up 4 says "after each drive". Two cases break this. A session killed mid-node, or a remote job ended at its time limit, never reaches a post-drive step. A new job that continues from the pushed branch sees only the committed files.
Change: require the feed to be idempotent and re-derivable from files on the next drive, or by the watcher. Name which files must be committed for a remote continuation, deferring the commit timing to fork 05.

**SF6. Length and verdict break the brief's limits.**
The file is 5,505 words against 2,000–4,000. The verdict has 12 sentences against 3–8. Cuts:
- Fold §2 into §1 (about 200 words).
- Cut §8 to two sentences.
- Cut §5's entry-points row and the entry-points quote to one line.
- Drop §7's TraceScene and "stays beside" rows, which are obvious.
- Cut Proposed answer items 3–6 to pointers to §4.2 and §6.
- Cut §5.1's five points to one line each.
- Cut the verdict to 6 sentences.

## Nice to Have

**NtH1.** The "Deliberately not covered" literal about dynamic imports is cited to `.claude/context/devscene-flow-host.md` → `## What it may depend on`. The literal list is `devscene-flow-host/tests/test_boundary.py:14-20`; the context doc carries only the paraphrase at `:31`. Cite the test.

**NtH2.** "About 1,580 test lines" counts the whole of `test_run_summary_command.py` (455), while the text says "the `write` cases" (419 + 484 + 221 + 455 = 1,579). Say the whole file, since the command moves with both verbs.

**NtH3.** The run-analytics size is stale. The `jq` libraries are now 1,038 + 746 = 1,784 lines, not #497's 1,669, and the port is about 2,500 lines with `run-analytics.sh`'s 729, not about 2,400.

Verified as stated:
- The flow host's pyproject: dependency `graphscene` (`:6-8`), the editable path source (`:15-16`) and the import-linter layers and forbidden contracts. GraphScene's contracts.
- `__init__.py:1-7` and `:21` (`__all__` empty). README `## What it is` holds the widened scope sentence.
- `finding_4.md:14-19`, `:34-35` and `:42-48` (route 2, both `stale-rule` entries).
- Line counts: `host/run_summary.py` 424, template 36, `task_run_phases.py` 506, `task_run_review.py` 211. With the 211-line command that is 1,388, matching "about 1,390".
- `task_run_phases.py`'s nine `records` imports.
- `atomic_file` and `machine_paths` are standard-library only. `observations.py` imports `commit_points` and two `records` modules, and is 501 lines.
- Only `run_summary.py`, the command and `task_run_review` import `task_run_phases` / `task_run_review`. No `write`-route module imports `graphscene`.
- `WRITE_VERB` at `:63`. `node_sessions.py:94`, `:345-402`. `run_driver.py:84`, `:361`.
- `plan_orchestration_instructions_autonomous.md:288`, `run_reports.md:28`, `run-summary.sh:10-11`, `:50-53`, `:60`.
- `layout.ts:11-16`, `:29`, `:31-32`. `stage.ts:51`, `writeProtection.ts:335`, `checks.ts:5627`.
- `harness-run-lib.sh` mirror block (`:7104-7119`), `:7159` and `:7236`, whose `PYTHONPATH` names exactly two packages. `python-service.sh:104`, `:111-121`.
- `conventions.md:32`, `:35`, `:51`, `:178`, `:180`. `SessionUsage` at `claude_executor.py:86-106`. `LaunchSink` at `run_control.py:96-99`. `test_boundary.py:53-55`, `_names_from_root` (`:102`).
- Watcher `record_run_analytics` at `:4463`, called at `:3874`. `run-analytics.sh` reads `node-sessions.jsonl` at `:408`.
- `02-flow-host-module-map.md:137`, `:140`, `:142-147`. `06-suite-as-built.md:50-51`, `:95`, `:188`. PTL:274. `_brief.md:28`.
- #621 Q3 wording and `## Decided`. #494 `## Not this branch's work`.
- Web: import-linter, root-level external packages only, `include_external_packages = True`. Entry-points spec wording and group naming. OTLP: "general-purpose telemetry data delivery protocol", gRPC and HTTP, `/v1/traces`, traces Stable. OpenInference: a monorepo with `openinference-instrumentation-<framework>` and `openinference-semantic-conventions`.
- Settled framing holds: no reopened decision, deployment shapes (b) and (c) are kept open, and no GraphScene emission is shaped after a DevScene meaning.
