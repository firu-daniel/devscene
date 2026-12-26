# Run summary — feat_terminal_task_reviews_on_graphs

## Task run

**Outcome:** ready for review — 54 commit(s) on feat_terminal_task_reviews_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 20 of 20 done (305 of 305 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 3, covering type check and tests, with 2 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_reviews_on_graphs/statistics.md
- **Improvement observations:** 4 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_reviews_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: a unit's own detail file that is listed and lies under `--findings` is not in the commit, so its `**Cause:** ` line is not copied into the commit body. The plan names no such case; the wrapper's header already limits the cause to a detail file in the stage set. Reversible: one condition in `commit-on-branch.sh` and one test case.
- Task 3: `within` is a collection of files and folders, as `users_under`'s `paths` is, because a review's commit takes three places. A shared file outside it is named nowhere, the leave-out list included. Reversible: no caller passes `within` until Task 5.
- Task 4: an index in a `ReviewAnswers` state that no pair pending now has is dropped, not refused, since `state()` wrote it and the pair may have been used in between; reversible, as one line of `ReviewAnswers.restored`.
- Task 5: a meta-review file of an interrupted review that the user changed too is not kept as the run's: it counts as the user's and stays out of the commit, since nothing asks about it before the review starts. Reversible: one line of `_put_back`.
- Task 5: `GuardedLoopFunctions` takes `generator`, `None` by default, because its caller `loop_run.py` is Task 6's. A review's commit without it is refused. Reversible: Task 6 passes `generator=row.generator` and may make it required.
- Task 9: the drive's end mark and the node a session ends at are plain parameters, `drive(until=…)` and `drive_session(until=…)`, and `kill_at_commit` names a review by the index kind `unit-commit-lib.sh` gives it, such as `arch_review`. Reversible: names in test support alone.
- Task 10: the difference is pinned in `test_two_rounds_of_a_reviewers_questions` rather than fixed here. Reversible: once `_pair` finds that usage, the case drops `_without_reports` and its two literals become one.
- Task 11: the parity review has no case of its own, because its graph differs from the architecture review's in names alone; reversible, as one more case.
- Task 12: the parity review has no case of its own, because its graph differs from the architecture review's in names alone; reversible, as one more case.
- Task 16: `autonomous_pause_and_ledger.md` §1.6 keeps `A1.5f` in its example subject; it tells nobody to flip that entry, and `.claude/context/conventions.md` quotes the example. Reversible: one word.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says that `run` and `returned` drive the task engine up to the ledger's `A`, every task committed. After this branch they drive it through the four reviews and their fixes, up to `C2f`. Restate that sentence by a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: `## Cores, forks and the single-owner rule` says that the session of a task run typed in a terminal commits nothing until every task is committed and the ledger's `A` is ticked. After this branch it commits nothing until the last review's fixes are committed and `C2f` is resolved. Restate that sentence by a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/devscene-flow-host.md`, the rule on rendered lines and `flow-walker.sh`'s wire grammar, says `run` and `returned` drive the task engine up to the ledger's `A`, every task committed. After this branch they drive it up to `C2f`, the skeptic review's findings fixed. Restate it through a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md`, the rule on a commit step being `<commit_call>` with its arguments, says the session of a task run typed in a terminal commits nothing until every task is committed and the ledger's `A` is ticked. After this branch it commits nothing until the reviews are finished and `C2f` is resolved; the flow host makes those commits. Restate it through a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` → `## Errors` says `run` and `returned` drive the task engine up to the ledger's `A`, every task committed; they now drive it through the four review rows until `C2f` is resolved. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says the session of a task run typed in a terminal commits nothing until every task is committed and the ledger's `A` is ticked; it now commits nothing until the reviews' findings are fixed and `C2f` is resolved. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/devscene-flow-host.md`, the rule on rendered lines and `flow-walker.sh`'s wire grammar, says `run` and `returned` drive the task engine up to the ledger's `A`, every task committed. They now drive it through the four review rows until `C2f` is resolved. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/plugin.md`, the rule on a commit step being `<commit_call>` with its arguments, says the session of a task run typed in a terminal commits nothing until every task is committed and the ledger's `A` is ticked. It now commits nothing until the reviews' findings are fixed and `C2f` is resolved. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
