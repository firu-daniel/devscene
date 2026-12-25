# Run summary — feat_terminal_docs_run_on_graphs

## Task run

**Outcome:** ready for review — 55 commit(s) on feat_terminal_docs_run_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 22 of 22 done (335 of 335 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 2
- **Review fixes:** 4 of 4 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_docs_run_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_docs_run_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: a text whose frame is present but whose shape is otherwise wrong (column-0 text in the reply, text after the trailer) is left as it stands, as `pis_unwrap_vlines` does, so it is judged `infra`. Reversible: one function decides it.
- Task 1: a framed result whose reply is blank is `undelivered` like an empty text. Reversible: one condition decides it.
- Task 2: `terminal_record.py` also exports `new_step()`, which makes the `step` token for Task 3's `hold`; reversible, since nothing calls it yet.
- Task 2: with several return files absent, `refusal_of` names the first in hand-out order; reversible, since only the wording of one line depends on it.
- Task 3: `TerminalDrive(repo_root, state_dir, branch, *, narrate)` takes the line sink once, and rows are given `drive.narrate` through the command's narrator; reversible, since only Task 9 builds a drive.
- Task 3: `TerminalSessions` writes no observation and no run report, and takes no `run_reports`; reversible, since a docs run keeps no observations file and none of its agents reports.
- Task 3: the attempt lines of `exhausted_attempts` carry the dispatch count (`#1`), where `NodeSessions` has its stream number; reversible, a text only.
- Task 4: when a run passed more than one version of the checklist, `screened_checklist` is the digest of the file on disk if the screen passed it, else one of the passed digests; reversible, since every one of them passed the screen and an unscreened edit matches none.
- Task 4: the undecodable-state message is one constant, `single_row.py` → `BAD_ROW_STATE`, used by both rows; reversible, a text only.
- Task 4: the rows narrate through the request's own `narrate`, so whoever builds a request with a `terminal` gives it `TerminalDrive.narrate` behind its narrator, as Task 3's note states; reversible, since only Task 9 builds a drive.
- Task 5: when the uncommitted changes cannot be read, the guarded function also answers `Failed("agent", …)` and the run asks. Reversible: one `except` branch.
- Task 5: a put-back is also refused for a folder that holds a path of `users_paths`. Reversible: one expression in `_executor`.
- Task 5: the document of an open entry outside `docs.root` is not looked at, since the row refuses such an entry and touches nothing. Reversible: one condition in `_open_work`.
- Task 6: "any uncommitted change" leaves out two kinds of file that `uncommitted_changes` reports in a checkout nobody has edited: one git would store as what `HEAD` holds (line-ending conversion), and one at `HEAD` under a filter driver (such as Git LFS). Counting them would park such a checkout for good, since a commit does not clear them. The cost: a real uncommitted edit to a filtered file is not asked about. It is in the record, so it is not committed unless a fix changes the same file, and the commit wrapper refuses that file. Reversible: one helper, `_users_changes`. So a record may hold those files, and "a clean tree" means clean but for them.
- Task 7: `end_drive` returns any outcome other than `handed_off` as it is, so both commands may call it whatever the drive ended in; reversible, since the guard is one line.
- Task 8: when one file of an answered pair would be overwritten in `answered/`, its partner is left at the top level too. Moving the question alone would put it beside another question's answer, and moving the answer alone would open the question again. Reversible: it is one check in `terminal_questions.py` → `_archive`.
- Task 9: a value with a `$` in any flag of the two verbs is a usage refusal, since a quoted `then:` command would otherwise hold one; reversible, one check in `arguments.py`.
- Task 9: the drive is given no `HARNESS_JOB_DEADLINE_EPOCH`, since the plan lists no `budget` reason and only a GitHub job has a deadline; reversible, one filter in `terminal_run.py`.
- Task 9: the run driver's drive-end commit of the run reports record is not made, since no agent of a docs run adds to that record; a record another run left uncommitted stays as it is. Reversible, one call.
- Task 9: `note:` lines carry no phase prefix, `summary:` is an absolute path, and the screen's heartbeat, which no headless drive prints, says `iter 0`; reversible, texts only.
- Task 11: a headless drive is cut at the screen in one form only, since the screen's reviewer writes no file; reversible, one parameter.
- Task 11: the user's edit of a document whose review passed is made while its reviewer is out, because the review's answer and the commit are taken in one call; reversible, one case.
- Task 16: the bounds sit under their own `## The bounds` heading, which the plan does not name. It is reversible: nothing cites it.
- Task 17: on `done` with no `summary:` line, the session says that the run's summary section is not committed. The plan does not cover that case; it is reversible, being one sentence.
- Task 17: a value of the first command that holds a space goes in single quotes, as the printed `then:` commands quote it. It is reversible, being one sentence.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — `.claude/context/devscene-flow-host.md`: `## Errors` says that `devscene-flow-walker` reaches the walk only through `start_walk`, `record_outcome` and `current_step`, never `Walker`'s own methods. The new `run` and `returned` verbs drive the docs engine through `run_engine` instead. The restatement would keep the rule for `start`, `next`, `current` and `check-round-file`, and add that `run` and `returned` go through `run_engine` with a `TerminalDrive`. In `## Records, and which one is the truth`, the list of facts passed on `EngineRequest` would also name its `terminal` value. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — `.claude/context/plugin.md`: the commit-step bullet of `## Cores, forks and the single-owner rule` gives the autonomous docs flow as a flow whose session commits its documents through the wrapper's subject form and its run summary section through `--artifact run-summary --push`, citing two headings this branch removes from `docs_orchestration_instructions_autonomous.md`. The restatement would name the docs phase of a delivery run as the example, cite `plugin/instructions/commit_calls.md` for the call's rules, and say that the flow host makes a docs catalog run's commits on both routes. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. (1) `## Errors` says the walker command reaches the walk only through `start_walk`, `record_outcome` and `current_step`. After Task 9 that holds for the four existing verbs only; `run` and `returned` drive the docs engine through `run_engine`. (2) `## Records, and which one is the truth` lists the facts `run_engine` alone sets on `EngineRequest` as `fix_unfinished`, `fixes_planned` and `row_ran`. Task 7 adds `screened_checklist`, the digest of the checklist the run may commit, handed to the documents row. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. `## Cores, forks and the single-owner rule`, the commit-step bullet, says the autonomous docs flow commits its documents and its run summary section itself, and cites `docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` and `## The run's section of the run summary`. After Tasks 16 and 17 the flow host makes those commits on both routes, the commit rules live in `plugin/instructions/commit_calls.md`, and the docs phase is the flow that still uses the subject form. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the commit-step bullet. It says the autonomous docs flow commits its documents through the wrapper's subject form and cites `plugin/instructions/docs_orchestration_instructions_autonomous.md` for the commit rules and the run summary section. After this branch the flow host commits a docs catalog run on both routes through `--artifact docs-catalog-document`, only the docs phase uses the subject form, and the rules sit in `plugin/instructions/commit_calls.md` → `## Commit mechanics (single source of truth)`. Restate it by a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. Two sentences are falsified: that the command reaches the walk only through `start_walk`, `record_outcome` and `current_step`, which now holds for the four older verbs only, since `run` and `returned` drive `run_engine`; and the list of facts `run_engine` alone sets on `EngineRequest`, which gains `screened_checklist`. Restate both by a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/plugin.md, `## Cores, forks and the single-owner rule`, the commit-step bullet: it says the autonomous docs flow commits its documents through the wrapper's subject form and its run summary section through `--artifact run-summary --push`, citing `## Commit mechanics (single source of truth)` and `## The run's section of the run summary` of plugin/instructions/docs_orchestration_instructions_autonomous.md. Both headings are gone from that file: the flow host makes those commits, and the commit rules are in plugin/instructions/commit_calls.md. Follow-up: /devscene:analyze plugin or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says the walker command reaches the walk only through `start_walk`, `record_outcome` and `current_step`, but its new `run` and `returned` verbs drive `run_engine`; `## Records, and which one is the truth` lists the facts `run_engine` alone sets on `EngineRequest` without `screened_checklist`; and `## What accompanies a new unit here` says every launch walks a `docs` row from its graph's start, but `returned` continues a saved walk. Follow-up: /devscene:analyze devscene-flow-host or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` — two rules are now false. `## Errors` says the command reaches the walk only through `start_walk`, `record_outcome` and `current_step`, but `run` and `returned` drive the engine through `run_engine`. `## Records, and which one is the truth` lists the facts `run_engine` alone sets on `EngineRequest` without `screened_checklist`. Follow-up: `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: `.claude/context/plugin.md` — the commit-step bullet of `## Cores, forks and the single-owner rule` says the autonomous docs flow commits its documents through the wrapper's subject form, and cites `## Commit mechanics (single source of truth)` and `## The run's section of the run summary` in `plugin/instructions/docs_orchestration_instructions_autonomous.md`. The flow host now makes those commits, the first section moved to `plugin/instructions/commit_calls.md`, and the second is gone. Follow-up: `/devscene:analyze plugin` or a hand edit.
