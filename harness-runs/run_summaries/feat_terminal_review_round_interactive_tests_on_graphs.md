# Run summary — feat_terminal_review_round_interactive_tests_on_graphs

## Task run

**Outcome:** ready for review — 60 commit(s) on feat_terminal_review_round_interactive_tests_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 27 of 27 done (415 of 415 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 2
- **Review fixes:** 5 of 5 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_interactive_tests_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_interactive_tests_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: the same README's later sentences still describe the round as it runs today: the `--engine user_review` graph order omits the new graph, and `R4` is "the one entry of a round that is the session's to flip". They were left alone because this task adds the file to the list only and the flow host changes in Tasks 7 to 10. No task names this README after this one, so they need an owner; Task 20 fits. Reversible: prose only.
- Task 4: While the ledger `HEAD` holds is not the round's, `round_start_commit` is `None` and the plan does not say what a writer does. `set_blocked` and `set_unchecked_server` then write nothing, since no later read could match the record. Reversible: one early return in `RoundTestReportStore._write`.
- Task 9: a list or UI-test plan that cannot be read when the row is picked again is its `RecordError`, not step 8's fault and not a further run of the row; the row's own `resolve` read both files just before, and the choice is one function, `_rounds_fixes_wait`.
- Task 12: `qa-tester` is scripted for typed drives alone, through the `tests` of `answers_in_a_terminal`, as in a task run. A headless round marks `R4` skipped and starts no tester. Reversible: one more agent in `RoundPlanningRun._plant_cli`.
- Task 13: a case of `test_terminal_round_starts.py` about the update stops through the `STOP` file after the tick of `RU`, with the suite's own `last="RU"`, not with `until` at `test`, which needs a dev server. Reversible: one argument per case.
- Task 22: The opening says that the `phases.qa` gate is met whenever a `findings:` line names a list. Row `E.3` of the unit loop tells its reader to skip the row unless the live configuration has `phases.qa` on. The core's rule to read that gate from the ledger instead sits in its Phase QA, which this fork no longer runs. A session that skipped would return with open entries and be handed the same list again. Reversible: one sentence.
- Task 22: The opening keeps the `QA` heartbeat tag, which also came from the core's Phase QA. Reversible: one sentence.
- Task 22: Under `## Override I`, a derived entry is also taken out when its condition no longer holds. The entries are now derived again after each failed test round, so "the layer review changed nothing" can become untrue later in the same user-review round. Reversible: one clause.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. The work falsifies four statements: that a drive hands over to the session only at a user-review round's open `R4` for the interactive tests (`## Errors`, the bullet on rendered lines), that the dev server exception under `## Shared code and constants` and the `commands.devServer` exception under `## Errors` hold for a typed task run alone, and that the listed rows handed the ledger's round leave the interactive tests out. Restated: the flow host runs a typed round's interactive tests too, over `user_review_interactive_tests`, starts the dev server in both typed flows, flips `R4`, and hands over at `R4` only for the fixes of a failed test round, with a `findings:` line. Route: a supervised `/devscene:analyze .claude/context/devscene-flow-host.md` or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. In `## Cores, forks and the single-owner rule`, the bullet on commit steps says that in a user-review round typed in a terminal the session makes the commits of the interactive tests, the tick of `R4` included. Restated: the flow host makes every commit of such a round except those of the fixes of a failed test round and their dispatch-additions record, which the session makes; the tick of `R4` is the flow host's. Route: a supervised `/devscene:analyze .claude/context/plugin.md` or a hand edit.
  - plan writer: stale-rule: `.claude/context/devscene-flow-host.md` — four statements become false: the dev server and the run copy's `commands.devServer` belong only to a task run typed in a terminal; the session is handed over to at any open `R4` of a user-review round; and the task engine's interactive-test fixes row is the only interactive-tests case the resolved checks describe. The restatement: a user-review round typed in a terminal starts the same dev server, the flow host runs its tests and ticks `R4`, and it hands over to the session only for the fixes of a failed test round. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md` — the commit-step rule says that in a user-review round typed in a terminal the session makes the commits of the interactive tests, the tick of `R4` included. The restatement: the session commits only the fixes of a failed test round and their dispatch-additions record; the flow host makes every other commit, the tick of `R4` included. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. The branch falsifies four statements: `run` and `returned` hand over to the session at a user-review round's open `R4`; the dev server that outlives its call, and the run copy's `commands.devServer` that `ensure_dev_server` runs, belong to a typed task run only; the list of rows handed `worked_in_this_drive` omits the new interactive-tests row if that row takes the fact; and only the task engine has an interactive-test fixes step without a ledger entry of its own. Restated: the hand-over comes only after a failed test round, for its fixes, and the dev-server rules cover typed user-review rounds too. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. The commit-step rule says that in a user-review round typed in a terminal the session makes the commits of the interactive tests, the tick of `R4` included. Restated: the flow host makes those commits and ticks `R4`; the session commits only the fixes of a failed test round and their dispatch-additions record. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: the commit-step rule says the session makes the commits of a user-review round's interactive tests, the tick of R4 included. After this branch the flow host makes those commits and the tick; the session commits only the fixes of a failed test round and their dispatch-additions record. Follow-up: a supervised /devscene:analyze plugin re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: the rules on `run` and `returned` (handing over to the session only at a user-review round's open R4), on the dev server's child process and on `ensure_dev_server` (both stated for a typed task run only) no longer hold. The restatement would say that the flow host also runs the interactive tests of a user-review round typed in a terminal, dev server included, and that the session is handed only the findings list of a failed test round. Follow-up: a supervised /devscene:analyze devscene-flow-host re-run or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` says that in a user-review round typed in a terminal the session makes the commits of the interactive tests, the tick of `R4` included. The flow host now makes them; the session commits only each fix of a failed test round and the dispatch-additions record. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/devscene-flow-host.md` limits two exceptions to a typed task run: the dev server as the one child process started through a shell (`## Shared code and constants`), and `ensure_dev_server` running the run copy's `commands.devServer` (`## Errors`). Both now hold for a user-review round typed in a terminal too. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - branch-reviewer: stale-rule: `.claude/context/conventions.md` → `## Commit-message policy` names `chore: Flow progress R4 for <branch>` as the worked example in `plugin/instructions/autonomous_pause_and_ledger.md`. That example now reads `RG`, and Finding 1 removes it. Follow-up: a supervised `/devscene:analyze conventions` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/plugin.md → `## Cores, forks and the single-owner rule`: it says that in a user-review round typed in a terminal the session makes the commits of the interactive tests, the tick of `R4` included. The flow host now makes them all, and the session commits only the fixes of a failed test round and the dispatch-additions record. Follow-up: a supervised `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Shared code and constants` and `## Errors` limit the dev server's exceptions (a command line that outlives the call, the run copy's `commands.devServer`) to a typed task run, and they now hold for a typed user-review round too; `## Errors` says `run` and `returned` hand over at a round's open `R4`, and they now do so only after a failed test round whose findings are open. Follow-up: a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule — .claude/context/conventions.md → `## Commit-message policy`: the paragraph on re-deriving the fixed subjects names `chore: Flow progress R4 for <branch>` as an `e.g.` in `plugin/instructions/autonomous_pause_and_ledger.md`, which no longer holds that example. Follow-up: a supervised `/devscene:analyze general` or a hand edit.
