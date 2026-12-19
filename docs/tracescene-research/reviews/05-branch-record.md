# Review — 05-branch-record.md
verdict: FAIL
Checks run 2026-12-15: 41 repository citations checked, 1 fetch (GitHub workflow-cancellation docs), 12 searches (grep / gh issue view 494, 504), 9 hard cases walked.

## Must Fix

MF1. §1.6 **Unverified** ("Whether a cancelled `Run DevScene` step lets the driver's `finally` run … no source checked states it"; repeated in Open questions and Fork verdict). A source is there, in the workflow the fork cites, and GitHub documents the mechanism.
- `cli/templates/github/workflows/devscene-run.yml:1035-1037`: "A cancelled or timed-out `Run DevScene` step kills the watcher with its session, so run_job's exit sweep never runs".
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation, step 4: the runner sends `SIGINT` to "the step's entry process" (here `bash autonomous-watcher.sh job …`, `:1033`). After 7 500 ms it sends `SIGTERM`, and 2 500 ms later "the runner kills the process tree".
- The watcher sets no `trap` (`grep -n "trap " scripts/autonomous-watcher.sh` finds only comments), and the driver is a grandchild started through `hr_flow_host_exec` inside `$( … )` (`:4127-4128`). Python's `finally` (`commands/run_driver.py:357-365`) runs only on an exception in the driver's own process, and nothing is shown to forward the signal there. `commit_run_reports` also pushes, which is unlikely to finish inside 10 s.
- Change: make this Documented (workflow comment, GitHub docs) plus Inference: the driver's `finally` cannot be relied on for a cancelled or step-timed-out job. Drop it from Open questions and the verdict's list of unverified points. Separately, note that the ordinary time limit ends as a clean driver `budget` stop. `HARNESS_JOB_DEADLINE_EPOCH` is set to the job start plus the step timeout (`host/time_budget.py:4-7`), so `finally` runs in that case. Only a dispatch that overruns the estimate, or a stop inside an exempt call (`time_budget.py:25`), meets the step-timeout kill (`devscene-run.yml:359-360`).

MF2. The `D` row's design omits the flag that its model pattern rests on. The fork says "the flag `atomicWithPredecessor` from `docs/run-phases-graph-research/README.md` §4 is not needed, because the summary and the tick are one node" (Proposed answer → graphscene). That is wrong on two counts.
- The flag is live GraphScene schema (`graphscene/src/graphscene/schemas/flow-graph.schema.json`, `adapters/builder.py`, `engine/static_check.py`), not a research proposal.
- The statistics row the fork copies sets `"atomicWithPredecessor": true` on `commit`, "so no pause leaves the file uncommitted between the two" (`scripts/flows/task_branch_statistics.graph.json:3`, `:56-59`). In the fork's own table, `write_summary` and `commit_summary` are two nodes. Without the flag, PAUSE and the time check are asked between them (`host/time_budget.py:18-19`, `EverySet`).
- The same graph routes a refused commit (`not_committed`) to `tick` (`:62-64`). The fork's `tick_done` fires "only when `write_summary` failed". A refused summary commit then leaves `D` open, and the driver hands `D` off again, which is the step-8 fault (`host/engine_run.py:53-55`) or a loop.
- Change: flag `commit_summary` `atomicWithPredecessor`, add `not_committed → tick_done`, and correct the graphscene bullet: the flag is reused, not avoided.

MF3. §3.2 "The drive end still commits the reports record … It finds the record already clean when the summary read it, so it commits nothing new" is wrong.
- The driver records Phase B and C2 returns during the drive and commits them only at drive end (`commands/run_driver.py:31-34`; `scripts/commit-on-branch.sh:340-342`). When B, C2 and `D` run in one drive, the record is dirty when `write_summary` reads it. The fork's own next paragraph says so ("it sees this drive's dirty entries").
- `--artifact run-summary` stages only `run_summaries/<branch>.md` (`scripts/lib/unit-commit-lib.sh:653-656`), so the summary commit lands first and the reports commit lands after it.
- A refused drive-end commit puts the record back to its `HEAD` bytes, which discards this drive's entries (`host/run_reports.py:17-19`). The committed summary then cites returns the committed record does not hold.
- Change: state the order (summary, then reports record). Either commit the reports record before `write_summary` inside the `D` row, or accept and label the mismatch.

## Should Fix

SF1. §1.6 and §3.3 treat a driver-side refusal as leaving the record "dirty". On the driver path a refusal reverts the record and loses the drive's entries (`host/run_reports.py:17-19`). "Carried by the next `run-reports` commit" holds only for the session path (`plugin/instructions/run_reports.md:30`). Gap 2 is therefore wider than "a dirty record dies with a job", and the bundle proposal does not cover it. Restate gap 2, and the `driver park …` row of the §1.6 table.

SF2. §3.3's bundle proposal cites "a committed copy always wins" (`docs/remote-execution.md` → `**Central state.**`) as its restore rule. Under that rule a dirty record in the bundle never wins over the committed one, although the dirty copy is newer by construction. Name a rule that works (restore when the bundle copy differs from `HEAD` and the branch tip has not moved), or drop the analogy.

SF3. Hard case: a refused push is not walked. The `D` row's `commit_summary --push` can commit locally with the push refused. On the local route the watcher's push-refusal pass then owns the teardown, and `record_run_analytics` records nothing (`scripts/autonomous-watcher.sh:4471-4474`). On a job, `Push the branch` retries under `always()` (`devscene-run.yml:1044-1073`). Add the row to §1.6 and to the proposed survival column.

SF4. Framing: the trace exporter is homed in "bridge or `tracescene`" (Proposed answer table, §3.5). It reads DevScene's records (ledger, analytics, reports, summary), so in `tracescene` it would make sense only with DevScene. Pin the DevScene-records reader in the bridge, with `tracescene` receiving a neutral feed.

SF5. Citations off or misattributed:
- `host/commit_points.py:5-20` does not say that "every commit a run makes goes through the main checkout's wrapper, except the watcher's plumbing commits"; it describes `commit_artifact`'s call. Cite `docs/watcher.md:266` alone, or label the sentence Inference.
- `scripts/autonomous-watcher.sh:4455-4457` (job-mode push) is `:4457-4459`.
- `:4129-4130` (`hr_flow_host_exec`) is `:4127-4128`.
- `scripts/lib/harness-run-lib.sh:6344-6345` ("never committed") is `:6346`.
- `host/engine_run.py:30-46` says nothing about gate rounds (§3.2, gap 5). Cite `host/gate_rounds.py` only.

SF6. Length: 5 017 words against 2 000 – 4 000. Concrete cuts, about 1 200 words in all:
- merge §1.1's table and §1.6's table into one table (record × ending);
- cut the "By party" list, which restates §3.1 – §3.7;
- shorten §3.7 to the three needed changes, because the Proposed answer table repeats its rows;
- reduce the Route paragraph (line 9) to the files not already cited inline;
- shorten §4 to the order table plus one sentence, because the Follow-up branches repeat it.

## Nice to Have

NtH1. §1.6 table, driver row: `STOP_WORDS` also holds `kill-switch` (`commands/run_driver.py:14-15`). Add it.

NtH2. §2 gap 1: the claim that nothing retries a `completed` run with no summary rests on `docs/watcher.md:17`. Quote the clause that makes a finished ledger read as `completed` after a non-zero session exit, or label that step Inference.

NtH3. Follow-up 2 (`feat_done_summary_driver`) should also carry the `atomicWithPredecessor` flag and the `not_committed → tick` edge (MF2), so its planning session does not rediscover them.

Verified as stated:
- `commands/run_summary.py:4-9`, `:25-27`, `:123-140`; `host/run_summary.py:9-11`, `:18-19`, `:386-398`; `host/run_reports.py:14-22`, `:66-99`, `:102-124`, `:115`; `host/node_sessions.py:345-365`; `commands/run_driver.py:14-18`, `:31-34`, `:359-365`; `host/phases.py:13-15`, `:87-102`; `host/engine_run.py:56-57`; `host/statistics_step.py:205-212`.
- `scripts/commit-on-branch.sh:304-305`, `:336-342`, `:673-676`; `scripts/lib/unit-commit-lib.sh:649-656`; `scripts/autonomous-watcher.sh:1441`, `:3866-3879`, `:3935-3936`, `:4091-4092`, `:4434-4438`, `:4467-4473`, `:4492-4508`, `:5377-5383`; `scripts/run-summary.sh:55-60`; `scripts/restore-run-copy.sh:2-5`, `:30-34`; `scripts/lib/harness-run-lib.sh:6323-6340`; the `scripts/` and `cli/templates/scripts/` copies are identical.
- `plan_orchestration_instructions_autonomous.md:285-296`, `:338`; `run_reports.md:28-30`; `autonomous_pause_and_ledger.md` §1.8; `user_review_fixes_instructions_autonomous.md:110`, `:162`; `docs_orchestration_instructions_autonomous.md:25`, `:59`; `records/run_reports.py:36-43`.
- `.gitignore:44-45`, `:90-91`; `docs/watcher.md:256`, `:260`, `:264`, `:266`; `docs/remote-execution.md` → `**The bundle expires.**`; `devscene-run.yml:1023-1033`, `:1044-1086`.
- #504 → **Done summary on the driver** ("the `D` flip with the run summary file in one commit"), **Phase D, the tail** ("written, nothing to write, or failed and logged"), **Phase D (`R5`)**, *Not in scope* ("stay in the outer loop"); #494 → "not reported".
- Hosting shapes (b) and (c) are kept open (§3.5).
