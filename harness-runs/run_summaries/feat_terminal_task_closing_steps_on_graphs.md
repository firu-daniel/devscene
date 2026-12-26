# Run summary — feat_terminal_task_closing_steps_on_graphs

## Task run

**Outcome:** ready for review — 55 commit(s) on feat_terminal_task_closing_steps_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 26 of 26 done (395 of 395 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 1 of 1 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_closing_steps_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_closing_steps_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: with the flag the record is written on every change and when a drive starts, also with an empty `text`, and a landed commit leaves it in place. Otherwise a first call with no entry would lose the drive's heading, and a call after the commit would lose its drive. Reversible: only `_save_record` decides it, and a headless `start` reads an empty `text` as no entries.
- Task 1: an entry of the drive that was committed and that the file no longer holds is not written again, because the user took it out. Reversible: one condition in `_with_owned`.
- Task 3: a line between a note's heading and its first field joins the evidence, since no field comes before it; reversible, one default in `session_notes.py` → `_note`.
- Task 3: a heading with no problem text reads `not given`, because `Observations` refuses an empty problem and one such note would keep every note out; reversible, one expression in the same function.
- Task 3: text that is not UTF-8 counts as an unreadable file (`RecordError`, `NOT_WRITTEN_LINE`), and the notes file stays; reversible, one `except` clause.
- Task 4: a closing file that is deleted, or is no regular file, is the user's in every case, also the statistics while the walk stands at `write` or `commit`. The run never leaves one so. Reversible: one condition in `_told_apart`.
- Task 4: a summary whose section `HEAD` already holds is the user's when it is changed, because the run writes that section once. Reversible: one condition in `_is_task_run_summary`.
- Task 5: an error while the digest is stored after a function has run is one narrated line and changes no answer, because the function's effect has already happened. At worst the next call asks one needless question. Reversible: one `except` in `GuardedClosingFunctions.run`.
- Task 6: the new template also carries the reason, `USERS_CHANGES_CAUSE` or `NOT_CHECKED_CAUSE`, besides the file's path, so that one text is true for a user's change and for a check that failed. It is wording only and can be changed in one file.
- Task 9: the run summary is a field of its own in `Outcome` and `LandedCommit`, not in `files` or `tree`, because its section may differ between the routes. Reversible: only the support code reads it.
- Task 9: the headless drive's log moved to `state/autonomous_logs/feat_x.log` of the main checkout, where a typed run looks for the observations record. Reversible: one constant.
- Task 9: with `closes` the branch is cut from a `main` also when `docs` is off, since the closing observations read the commits since it. Reversible: one condition.
- Task 11: the held push is planted as a real unpushed workflow file, since the statistics row ends at its commit and only the check after the row sees the hold. Reversible: one helper of the new suite.
- Task 12: the clock of both commands is replaced by one that moves a minute per reading, because two drives in one second share a heading and so a section. Reversible: one fixture of the new suite.
- Task 13: the clock of both commands is replaced by one that moves a minute per reading, as in `test_terminal_observations_agreement.py`, because two drives in one second share a section. Reversible: one fixture of the new suite.
- Task 14: "between its write and its commit" is a call killed at that commit, since both nodes run in one call and nothing else lets the user act between them. Reversible: one helper of the new suite.
- Task 14: "after the last step" is an edit made once a call was killed right after the summary's commit landed. The edit is then screened by the next `run`, before the checks. Reversible: one helper of the new suite.
- Task 19: the session says the run was already finished only when its first call ended in `action: done`. The flow host prints that note for every `run` that drives no table row (`EngineOutcome.already_finished`), which includes the `run` after an answered end-of-run question, where this session itself finished the run. Reversible: one sentence in `## The session's part`.
- Task 19: the notes that explain a missing summary may come from an earlier call of the session, for the same reason, and with no such note the session says that the branch holds no committed summary. Reversible: two sentences in the same step.
- Task 20: the two entries read off the committed files have fixed headings, so a second session finds them, and those headings differ from the flow host's own closing entries (`ROUNDS_PROBLEM`, `NO_FIX_PROBLEM` in `closing_observations.py`), because the flow host drops a note whose heading is already recorded. Reversible: two headings in `## Override I`.
- Task 20: a QA round counts towards the three when it failed, which is the module's rule for a round-suffixed folder. A round that passed leaves no merged index and is not counted. Reversible: one sentence in `## Override I`.
- Task 20: a round count that changed after a halt is corrected inside the entry already there, so the note stays single and true. Reversible: one sentence.
- Task 20: a blocked test's cause and an unverified dev-server liveness, which the core's Phase E keeps for its Done summary, are noted as problems, because this fork no longer writes a summary. Reversible: one sentence.
- Task 20: the resume rule names Phase E's two detail indices, so a second session finishes the open findings of a committed QA round before it tests again. It follows `review_files.md` → `## Reading a saved review`, which `review-files-corpus.test.mjs` expects this fork to cite while `docs/instruction-files.md` lists it. Reversible: one sentence in `## Override G`.
- Task 22: both documents listed the closing phase's dispatch-additions record as a step of every run. It now reads *"where a session runs the phase"*, because the flow host adds nothing to a prompt on either route, so only a user-review round typed in a terminal writes one there. Reversible: one clause in each document.
- Task 25: the reader also needs what a headless run does with uncommitted files when it takes over during the end-of-run checks, so `docs/cli.md` states it from the rule of `host/end_of_run_step.py`. It is reversible: one item under **Changing routes.**

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. Under `## Errors`, the last bullet says that `run` and `returned` drive the task engine through the documentation phase until the ledger's `Dd` is resolved, handing over to the session at an open `E` and at the first open entry after `Dd`. This branch falsifies it: they drive the engine's whole table through `D`, then the end-of-run checks, and hand over only at an open `E`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. In `## Cores, forks and the single-owner rule`, the commit-step bullet says that the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`, and from the first entry after `Dd`. This branch falsifies the last part: the flow host makes every commit after the interactive tests, the closing steps' and the end-of-run fixes' included, so the session commits only for the interactive tests and `E`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-run-report.md. In `## Rendering and the summary file`, the `append_section` bullet cites `devscene-run-report/src/devscene_run_report/render/run_summary.py` as the place of `TASK_RUN_HEADING`. This branch moves the constant to `devscene_flow_host.records.run_reports`, beside `DOCS_CATALOG_HEADING`, and that module only imports it. Follow-up: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the wire-grammar rule: it says `run` and `returned` drive the task engine until the ledger's `Dd` is resolved and hand over at an open `E` and at the first open entry after `Dd`. After this branch they drive the engine's whole table and the end-of-run checks, and hand over only at an open `E`. Restate by a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the commit-step rule: it says the session of a task run typed in a terminal commits for the interactive tests, the ledger's `E`, and from the first entry after `Dd`. After this branch that session commits only for the interactive tests and `E`, and the flow host makes every other commit. Restate by a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the bullet on `<commit_call>`, says the session of a task run typed in a terminal commits for the interactive tests and from the first entry after `Dd`. After this work it commits only for the interactive tests (`E`), and the flow host makes every other commit, the closing steps' and the end-of-run fixes' included. Restate it in a supervised `/devscene:analyze plugin` re-run or by hand.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the bullet on rendered lines and the step verbs, says `run` and `returned` drive the task engine until `Dd` is resolved and hand over at an open `E` and at the first open entry after `Dd`. After this work they drive the whole task table and then the end-of-run checks, and the only hand-over is at an open `E`. Restate it in a supervised `/devscene:analyze devscene-flow-host` re-run or by hand.
  - branch-reviewer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`, the `<commit_call>` bullet, says the session of a task run typed in a terminal also commits "from the first entry after `Dd`". It now commits only for the interactive tests and the ledger's `E`; the flow host makes every other commit. Follow-up: restate it with a supervised `/devscene:analyze plugin` run or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` → `## Errors`, the bullet on rendered lines, says `run` and `returned` drive the task engine only until `Dd` is resolved and hand over at an open `E` and at the first open entry after `Dd`. They now drive the whole table and the end-of-run checks, and hand over at an open `E` alone. Follow-up: restate it with a supervised `/devscene:analyze devscene-flow-host` run or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md, `## Errors`, the bullet on a rendered line a caller parses: it says `run` and `returned` drive the task engine only through the documentation phase until `Dd` is resolved, and hand over at an open `E` and at the first open entry after `Dd`. They now drive the whole table to `D` and then the end-of-run checks, and hand over at an open `E` alone. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the bullet on a commit step: it says the session of a typed task run commits for the interactive tests, the ledger's `E`, and from the first entry after `Dd`. The session now commits only for the interactive tests and the flip of `E`; the flow host makes every other commit, the closing steps' and the end-of-run fixes' included. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
