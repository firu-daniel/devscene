# Run summary — feat_terminal_review_round_end_on_graphs

## Task run

**Outcome:** ready for review — 62 commit(s) on feat_terminal_review_round_end_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 27 of 27 done (395 of 395 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 5 of 5 findings fixed
- **Skeptic review:** 3 of 3 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_review_round_end_on_graphs/statistics.md
- **Improvement observations:** 6 observation(s) logged → harness-runs/improvement_observations/feat_terminal_review_round_end_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 6: the new argument value for a headless drive to its own end is `until="R5"`, as `task_planning_run.py` takes `until="D"`. `stops_after("R5")` is refused. Reversible: one name in a test-support module.
- Task 6: the wrapper refuses the call without a tick that the digest and completion steps make after a ref lock, because the planted wrapper never answers one. Reversible: one more accepted form.
- Task 8: the suite gives the planted commit the subject of the round's ledger commit, and commits an observations file after it. Without them the real summary command cannot tell where the round starts, and `R5o` is ticked with no file, which no real round leaves. Reversible: three lines of the suite's own `plant`.
- Task 9: the digest that is not written is made to fail by a directory at its path, since a read-only folder puts a random temporary name in the entry. Reversible: one helper of the suite.
- Task 11: each stop is one case, STOP before the digest and the other two before the completion, continued on one route. Both rows take the same signals. Reversible: more parameters of one test.
- Task 11: a stop is placed as the engine enters the step's row, by a wrapper around the row's runner, since a file placed any earlier stops the drive before that row. Reversible: one helper inside the test.
- Task 12: both kinds of checkout are used for the changes the steps have no business with and for a change of either file made before its step and then committed; every other case runs in a run copy alone, as in the model suite. The guard with the main checkout is proved for the rest by `test_terminal_closing_users_changes.py`. Reversible: more parameters of one test.
- Task 12: the edits of the review file and of the task prompt are made by a wrapper around the guard, right before the digest's commit and the section's, since neither step starts an agent during which a stand-in could act. Reversible: one helper.
- Task 12: the headless run that takes over is two cases, one for each file, edited while its own step is the open one. In each window `unfinished_digest_paths` and `unfinished_summary_paths` name that step's file alone. Reversible: parameters of one test.
- Task 19: the report is also written before a halt or a pause that ends the session, not only before the flip of `R4`; otherwise a session that stops early would lose what only it knows, and no later session would find a file to add to. Reversible: one line in the fork's `## The report for the user`.
- Task 19: where `<ledger_hash>` cannot be found, the session adds none of the entries derived from it and goes on; Override M's wording for that case spoke of summary bullets, which are gone. Reversible: one sentence in `## Override I`.
- Task 21: the ride-on form left `### 1.6` as a whole, with its `--flip` refusals and `ledger_flipped:` values, not only for a round's session: `E` and `R4` are the only flips a session makes, and both forks issue them alone. `### 1.2`'s sentence on where a flip lands says the same. Reversible: prose in one file, no wrapper change.
- Task 26: the command that clears a reused branch name's leftovers now also removes `<stateDir>/scratch/session_report/<branch>/`, because the session adds to a report it finds there and shows it at the round's end. It is one line of documentation, so it is reversible.
- Task 26: the bullets on the statistics and the observations became **The closing steps.**, **What does not stop the closing steps.** and **Your own changes during the closing steps.**, the task run's names, so that all four steps stand together. No other document cites the old names as headings of `docs/cli.md`, so it is reversible.

**Dispositioned units:**
- Code review finding 2 — tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json; the cli/templates text is changed, the example's copy is not

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** Code review finding 2
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — its rule on what `run` and `returned` drive says the user_review engine runs only through its improvement observations and hands over at an open `R4` and then at the first open entry after `R5o`. After this branch it runs the whole table and hands over at `R4` alone, still with no end-of-run checks. Follow-up: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — the commit-step rule says the session of a typed user-review round makes the commits after `R5o`. After this branch it commits only for the interactive tests, the tick of `R4` included, and the flow host makes every other commit. Follow-up: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-run-report.md — the rules on `put_back_summary`, on the `put-back <branch>` verb with its exits and output, and on the `render` layer putting back a summary describe code this branch removes. The command then has `write`, `write-round` and `write-docs` only. Follow-up: a supervised `/devscene:analyze` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/plugin.md` — the commit-step rule says that in a user-review round typed in a terminal the flow host makes every commit up to the tick of `R5o`, and the session makes those after it. After this branch the flow host also makes the commits of `R5c` and `R5`, and the session commits only for the interactive tests, the tick of `R4` included. Restate it by a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/devscene-flow-host.md` — the `devscene-flow-walker` rule says that `run` and `returned` drive the user_review engine only through its improvement observations and hand over at an open `R4` and then at the first open entry after `R5o`. After this branch they drive its whole table, still with no end-of-run checks, and hand over to the session only at an open `R4`. Restate it by a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: `.claude/context/devscene-run-report.md` — the rules on the command's exit statuses and output name the verb `put-back <branch>`, its fault and its output lines. Task 14 removes that verb, which leaves `write`, `write-round` and `write-docs`. Restate them by a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md, the wire-grammar rule that `run` and `returned` drive the user_review engine only through its improvement observations and hand over at an open `R4` and then at the ledger's first open entry after `R5o`. The branch falsifies the second hand-over. Restate it as: they drive the round to its end, the clarification digest and the completion included, with no end-of-run checks, and hand over only at an open `R4`. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-run-report.md, the rules on the `devscene-run-summary` command line that list `put-back <branch>` among its verbs, its faults and its printed lines. Task 14 removes that verb. Restate them with `write`, `write-round` and `write-docs` alone. Route: a supervised `/devscene:analyze devscene-run-report` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md, the commit-step rule that in a user-review round typed in a terminal the session makes the commits after `R5o`. Restate it as: the flow host makes every commit of the round except those of the interactive tests, the tick of `R4` included, which the session makes. Route: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md: `## Errors` says `run` and `returned` drive the user_review engine only through its improvement observations, handing over at an open `R4` and then at the ledger's first open entry after `R5o`. They now drive the round to `R5` and hand over at `R4` alone. Follow-up: a supervised `/devscene:analyze` on that document, or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/plugin.md: `## Cores, forks and the single-owner rule` says that in a user-review round typed in a terminal the session makes the commits after `R5o`. The flow host now makes every commit but those of the interactive tests, the tick of `R4` included. Follow-up: a supervised `/devscene:analyze` on that document, or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-run-report.md: the `render` row of `## The internal layers`, the `put_back_summary` rule in `## Rendering and the summary file`, and the `put-back <branch>` verb, its fault and its output in `## Errors and output` describe a module and a verb this branch removes. Follow-up: a supervised `/devscene:analyze` on that document, or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md, `## Errors`: the rule that `run` and `returned` drive the user_review engine only through its improvement observations and hand over at an open `R4` and then at the first open entry after `R5o` is false. They now drive the round to `R5` and hand over at `R4` alone. Restate it with a supervised `/devscene:analyze devscene-flow-host` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md, `## Cores, forks and the single-owner rule`: the rule that the session of a typed user-review round makes the commits after `R5o` is false. The flow host makes them, and the session commits only for the interactive tests, the tick of `R4` included. Restate it with a supervised `/devscene:analyze plugin` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-run-report.md, `## The internal layers`, `## Rendering and the summary file` and `## Errors and output`: the rules on `put_back_summary`, `render/put_back.py` and the `put-back <branch>` verb with its output and exit statuses are false, because the module and the verb are removed. Restate them with a supervised `/devscene:analyze devscene-run-report` or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-run-report.md — the branch removed the `put-back` verb and `render/put_back.py`, but the document still states the `put_back_summary` restore rule (`## Rendering and the summary file`), lists `put-back <branch>` as an accepted command line and a put-back as a fault source, gives its output lines (`## Errors and output`), and has the `render` layer putting back a summary (`## The internal layers`). Follow-up: a supervised `/devscene:analyze devscene-run-report` or a hand edit that removes these.
