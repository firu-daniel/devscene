# Run summary — feat_done_summary_driver

## Task run

**Outcome:** ready for review — 53 commit(s) on feat_done_summary_driver ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 21 of 21 done (275 of 275 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** passed clean (no findings)
- **Branch review:** converged on attempt 1
- **Review fixes:** 1 of 1 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 2, covering type check and tests, with 1 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_done_summary_driver/statistics.md
- **Improvement observations:** 8 observation(s) logged → harness-runs/improvement_observations/feat_done_summary_driver.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 9: a non-zero exit's message keeps stderr's first line verbatim, its `run-summary: ` prefix included, since the plan says "stderr's first non-empty line" and its exit-2 case names no stripping; reversible by one `removeprefix`.
- Task 15: the run-complete graph's saved walk at `commit` is reached by `start("check")`, `next("complete", "check")`, `next("written", "write")`, read off `cli/templates/scripts/flows/task_run_complete.graph.json`; reversible by changing the helper `_save_complete_walk_at_commit`.
- Task 21: the off-reason paragraph's lead-in, *"A ledger whose … clarification digest entries are all done"*, also gained the run-complete entry (*"clarification digest and run-complete entries"*), so the sentence's condition matches the quoted reason it introduces; reversible by reverting that phrase.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/devscene-run-report.md → ## Rendering and the summary file states "The engine session commits the file through `--artifact run-summary`; this package never commits it." This branch makes the run driver's run-complete step commit the summary too, with the D tick in the same commit, so the restatement owed is "The engine session, or the run driver's run-complete step together with the D tick, commits the file through `--artifact run-summary`; this package never commits it." Route: a supervised `/devscene:analyze .claude/context/devscene-run-report.md` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-run-report.md → ## Rendering and the summary file: "The engine session commits the file through `--artifact run-summary`; this package never commits it." is falsified because the run driver's run-complete row now commits the summary too. The restatement would say the engine session or the run driver commits it through `--artifact run-summary`. Route: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-run-report.md → `## Rendering and the summary file`: "The engine session commits the file through `--artifact run-summary`; this package never commits it." is falsified, because the run driver's run-complete step (`devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py` → `commit_run_summary`) now commits the summary through `--artifact run-summary` together with the `D` tick; the follow-up that restates it: `/devscene:analyze devscene-run-report` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/devscene-run-report.md → `## Rendering and the summary file`: "The engine session commits the file through `--artifact run-summary`; this package never commits it." is falsified: the run driver's run-complete step (devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py → `commit_run_summary`) now commits the file through `--artifact run-summary` together with the `D` tick. Follow-up: `/devscene:analyze devscene-run-report` or a hand edit restating who commits the summary.
