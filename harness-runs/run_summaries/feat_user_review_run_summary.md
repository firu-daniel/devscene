# Run summary — feat_user_review_run_summary

## Task run

**Outcome:** ready for review — 54 commit(s) on feat_user_review_run_summary ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 17 of 17 done (280 of 280 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 4 of 4 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 3, covering type check and tests, with 2 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_user_review_run_summary/statistics.md
- **Improvement observations:** 6 observation(s) logged → harness-runs/improvement_observations/feat_user_review_run_summary.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: *"Every error message names the heading that was read"* and *"With the default, every answer and message stays the same"* conflict for the four messages that name no heading today. The task run's keep their wording; a round's end in `, in '## Survey — user_review round <n>'`. Reversible: it is one suffix in `_parse`, and no caller matches the text.
- Task 6: a QA folder "holds" `qa_review_0.md` when `HEAD` does, not the disk, because the layer reads a committed artifact at `HEAD`; reversible, one call in `_Round.qa`.
- Task 6: when the last statistics-failure entry has no evidence line, the cause is `None` and an earlier entry's is not used; reversible, one line in `statistics_failure_cause`.
- Task 7: the plan does not say whether the finding files and the fix-plan index behind a missing folder are read on disk or at `HEAD`; they are read on disk, as `task_run_review.py` reads the per-task files and `list_fix_plan_indices` lists the indices. Reversible: only `_assumptions` and `_folder_assumptions` read them.
- Task 14: Step 5's exception reads the *active round's* ledger, where the plan says *the ledger*: an older round's ledger is re-seeded, so its leftover file is not that round's Override M to commit. Reversible: one phrase in `branch-start-user-review-fix-autonomous.md`.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-run-report.md describes a package that renders and appends only the task-run section. This branch falsifies these rules: under `## The internal layers`, the `render` row; under `## Records, and how one is read`, that `Unreadable` is defined in `records/task_run_phases.py` (it moves to `records/phase_ledger.py`); under `## Rendering and the summary file`, the rules naming `render_task_run_section`, `task_run.md` and `append_task_run_section` as the only renderer, template and append; under `## Errors and output`, that any command line other than `write <branch>` is a refusal, and the success output; and under `## What accompanies a new unit here`, the row for a new line or form in the summary. The restatement would cover the round's section (`render/review_round.py`, `summary_templates/review_round.md`, the heading `## User-review round <n>`), the shared `append_section`, the round readers with their one boundary in `records/review_round_scope.py`, and the verbs `write-round` and `put-back`. Follow-up: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit after the merge.
  - plan writer: stale-rule: .claude/context/devscene-run-report.md — the work falsifies several rules: `render` holds only the task-run section and its append (`## The internal layers`); `Unreadable` and the source guard live in `records/task_run_phases.py` (`## Records, and how one is read`); `append_task_run_section` and `task_run.md` are the only append and template (`## Rendering and the summary file`, `## What accompanies a new unit here`); and any command line other than `write <branch>` is refused (`## Errors and output`). The restatement would name `records/phase_ledger.py` as the owner of the shared forms and `guarded`, `append_section` with both section templates, `render/put_back.py` as the restore of the summary file, and the three verbs `write`, `write-round` and `put-back`. Follow-up: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-run-report.md: the branch falsifies its statements that `render` renders only the task-run section, that `append_task_run_section` and `task_run.md` are the one writer and template, that any command line other than `write <branch>` is a refusal, and that success always prints `written:` or `unchanged:` followed by the section. The restatement would cover the user-review round's section and its append-once rule, and the `write-round <branch>` and `put-back <branch>` verbs with their output and exit statuses. Follow-up: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/devscene-run-report.md` — this branch falsifies several of its rules: `Unreadable` is now defined in `records/phase_ledger.py`, not `records/task_run_phases.py`, and the guard is `guarded`, not `_guarded` (`## Records, and how one is read`); the command also takes `write-round <branch>` and `put-back <branch>`, so a refusal is no longer any command line other than `write <branch>`, and `put-back` prints one line and no section (`## Errors and output`); the write-once append is `append_section`, used for a round's section and `review_round.md` as well as the task run's (`## Rendering and the summary file`, `## The internal layers`, and the row for a new line or form in `## What accompanies a new unit here`). Follow-up: a supervised `/devscene:analyze devscene-run-report` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/devscene-run-report.md` — this branch falsifies its rules that `Unreadable` is defined in `records/task_run_phases.py` and sources are read through `_guarded` (now `records/phase_ledger.py` and `guarded`), that `append_task_run_section` and `task_run.md` are the one append and template (now also `append_section` and `review_round.md`), and that any command line other than `write <branch>` is refused and success always prints the section (now also `write-round <branch>` and `put-back <branch>`). Follow-up: a supervised `/devscene:analyze devscene-run-report` or a hand edit.
