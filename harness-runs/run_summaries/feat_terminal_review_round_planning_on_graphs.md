# Run summary — feat_terminal_review_round_planning_on_graphs

## Task run

**Outcome:** ready for review — 60 commit(s) on feat_terminal_review_round_planning_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 31 of 31 done (469 of 469 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 1 of 1 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_planning_on_graphs/statistics.md
- **Improvement observations:** 6 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_planning_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: the guard asks for the user's files first and calls `before_final_commit` after it, right before the commit. The plan gives no order, and swapping the two is a local change.
- Task 6: the new park adds no observation, because the plan names none and Task 15 owns what the round observes. Adding one is a single call in `_ask_about`.
- Task 7: a fix-planning walk that is on disk but cannot be read is a saved walk, so its paths stay open to the row, as `host/run_files.py` → `read_start` treats it. Reversible: one condition in `_left_by_an_earlier_drive`.
- Task 7: with a started fix or test fix, the reading goes on to the answers that stay, so an open `RG` still gives its gate round's paths, as it does for a round with no fix started. Reversible: one early return in the same function.
- Task 8: `end_call`'s `engine` defaults to `task`, because the existing cases and `commands/terminal_run.py`, which Task 9 edits, call it without one. Reversible: Task 9 passes it.
- Task 8: the `handed_over` mark survives a later `start` or `resume` that finds `R5o` open and records nothing new, and goes as soon as an entry changes or a commit lands, so an entry not yet handed over is never dropped. Reversible: one flag in `Observations`.
- Task 8: `hand_over` on an unbound object or a target without `users_checkout` is a `ValueError`, since the plan defines it for `users_checkout` only. Reversible: one guard.
- Task 9: `read_screened_files` does not check that the question is a screen park, which `pis_park_pairs` does by its `Raised by: ` line: its one caller passes only what `unsafe_parks` returns, which is chosen by that line. Reversible: one condition in the reader.
- Task 9: when the last review file disappears during the call, a park that names no file names round 1's review file. Reversible: one expression in `terminal_run.py`.
- Task 10: the lines `Observations` logs during a hand-over that exits `0`, such as an unreadable record, go to stderr under the `flow-walker: ` prefix, since the plan gives stdout one line and names no place for them. A fault prints its one line only. Reversible: one loop in `main`.
- Task 10: a hand-over that only replaces an entry in place answers `observations: none`, since `hand_over` counts added entries only. Reversible: one condition in `observations_call`.
- Task 11: `drive_session` gained `before_reply`, what the user does before he answers a question, because a missing review file is answered by putting it there. Reversible: one optional argument.
- Task 12: a finished run is planted as files and saved walks at each graph's end, not driven there, because no planted wrapper runs a whole round on both routes. Reversible: only `plant_finished_task` and `plant_finished_round` know it.
- Task 12: the headless run that takes over ends at the first implementer's blocker, since `round_planning_run.py`'s commit wrapper commits no fix. Its prompt and its question name the finding and the round. Reversible: one scripted answer.
- Task 14: the user's "moved it away" is proved for an untracked file only, one per question that offers it, since the questions offer it for a file no commit holds. Adding a case is one more parameter.
- Task 15: the fixes and the later entries are ticked by hand before `R5o`, on both routes, since the planted wrapper commits no fix. Reversible: one helper in the new suite.
- Task 15: the step that fails at its commit is planted over a finished task run, so the file is tracked and the session puts it back. A file that was never committed stays on disk by the session's instructions, and its entries are then not lost. Reversible: one line of that case.
- Task 20: the header names the flow host's readers as the modules that import `SCREEN_ORIGIN`, not one by one, so a new reader needs no edit there. Reversible: comment text only.
- Task 23: the skip test of the observations step now asks whether the intake file is on disk, where it asked whether it is tracked, in both files. A session cut between the verb and the commit leaves the entries in an untracked file, and a second call then prints `observations: none`, so the old test would have dropped them. Reversible: one condition in each file.
- Task 24: step 11 now names step 4's **extend** outcome as its second way in, in place of the fork's resumability rule, because step 4 already sends **extend** there. Reversible: one clause.
- Task 25: the command's fixes step also says what to do when the fixes fork returns because an entry before `R3` is open: go back to the flow host's step and issue the first command again. Task 23 has the fork return to its calling command there, and no step received it. Reversible: one sentence.
- Task 26: the sentence "A `SAFE` verdict permits nothing that the permission profile or a guard withholds." stays, because no Work bullet names it. Reversible: one line of prose.
- Task 26: in `## Edit and resume`, "Add nothing to it." goes, as it speaks to a session that shows the park; "Route the new answer as the original's." stays, as it binds any reader of a re-asked question. Reversible: prose only.
- Task 27: the sentence saying that `prompt_injection_screen.md` owns the screen step now says that the run driver or the flow host runs the step, and that the file holds the agent's prompt and the rules for a parked file. Task 26 took the steps out of that file, so the old sentence was wrong for every flow. Reversible: one sentence.
- Task 27: the whiteboard's answer on how a run asks a question also names the round up to its committed fix plan, although the Work bullets name only two whiteboard sentences: it gave the round's planning questions no file. Reversible: one clause.
- Task 29: with class (i) gone, the class of the two shared contracts, (i-b), is now class (i). Its clarification-channel entry stays, marked as cited by no fork today, because the notes on moving that section still apply. Reversible: labels and one clause in one document.
- Task 29: `## 10`'s notes on the `next:`, `summary:` and `note:` lines now name the user-review round too, although no Work bullet names that section: they said `next:` is a task run's alone. Reversible: three sentences.

**Dispositioned units:**
- Code review finding 3 — tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json; the two cli/templates texts are changed, the example's copy is not

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** Code review finding 3
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. Two rules stop being true: that `run` and `returned` drive the docs engine and the task engine, each over its whole table and then the end-of-run checks, handing over only at a task run's open `E`; and the list of the command's verbs. The restatement would say that both verbs also drive the `user_review` engine, up to its committed fix plan, that such a round is handed to the session at its first open entry with no end-of-run checks, that the verb `observations` hands the planning's observations over, and that `.flow_walker_state/fix_plan_files/` is one more record kept beside the walk. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. The commit-step bullet names a docs catalog run and a typed task run as the ones whose commits the flow host makes, and the core and fork rules treat `user_review_fix_plan_writing_instructions_autonomous.md` as a mode fork of the fix-plan core. The restatement would say that in a user-review round typed in a terminal the flow host makes every commit up to the committed fix plan and the session those after it, and that the fix-plan core has one fork, the supervised one, while the autonomous file holds the session's part. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — the rule on rendered lines says `run` and `returned` drive the docs and the task engine, each over its whole table and then the end-of-run checks, and hand over to the session only at a task run's open `E`. After this branch they also drive the `user_review` engine up to its committed fix plan, hand over at the round's first open entry and run no end-of-run check there, and a third verb, `observations`, drives nothing. Restate it by hand or with a supervised `/devscene:analyze devscene-flow-host` re-run.
  - plan writer: stale-rule: .claude/context/plugin.md — the commit-step rule lists which commits the session of each flow typed in a terminal makes, and for a user-review round names only the docs phase's subject-form exception. After this branch the flow host makes every commit of such a round up to its committed fix plan, and the round's session commits only from `R3` on. Restate it by hand or with a supervised `/devscene:analyze plugin` re-run.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the rule on rendered lines a caller parses. It says that `run` and `returned` drive the docs engine and the task engine, each over its whole table and then the end-of-run checks, handing over to the session only at a task run's open `E`. After this branch they also drive the user_review engine, only up to its committed fix plan, with no end-of-run checks, handing over at the round's first open ledger entry, and an `observations` verb exists beside them. Follow-up: a supervised `/devscene:analyze` re-run on this document, or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the rule on commit steps. It says who commits in a docs catalog run and in a task run typed in a terminal, but not that in a user-review round typed in a terminal the flow host makes the commits of the round's start and fix planning, while the session commits from the fixes on. The restatement would add that split. Follow-up: a supervised `/devscene:analyze` re-run on this document, or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says that `run` and `returned` drive the docs engine and the task engine, each over its whole table and then the end-of-run checks, handing over to the session only at a task run's open `E`, and gives exit `1` for a `run` or `returned` while another call for the branch runs. They now also drive the user-review engine up to its committed fix plan, handing over at the ledger's first open entry with no end-of-run checks, and a third verb, `observations`, exists and is refused the same way. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md — the rule under `## Errors` says that `run` and `returned` drive the docs and the task engine, each over its whole table and then the end-of-run checks, handing over to the session only at a task run's open `E`. After this branch they also drive the `user_review` engine, only up to its committed fix plan, hand over at the ledger's first open entry and run no end-of-run checks there; a third verb, `observations`, drives nothing. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md — the commit-step rule in `## Cores, forks and the single-owner rule` says who commits in a docs catalog run and in a typed task run, and for a user-review round typed in a terminal names only the docs phase's subject form. After this branch the flow host makes every commit of such a round up to its committed fix plan, and the session commits only from `R3` on. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
