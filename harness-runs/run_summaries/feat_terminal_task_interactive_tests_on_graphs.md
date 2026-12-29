# Run summary — feat_terminal_task_interactive_tests_on_graphs

## Task run

**Outcome:** ready for review — 65 commit(s) on feat_terminal_task_interactive_tests_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 33 of 33 done (510 of 510 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 4 of 4 findings fixed
- **Skeptic review:** 2 of 2 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_interactive_tests_on_graphs/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_interactive_tests_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 1: the `docs/` hits of the grep that mean the marking step (`docs/run-phases-graph-research/` → *"E.1 mark-pass"*, `docs/work-report-research/` → the `ui_test_pass` rows) stay as written. They are dated research records of the text as it was read, and they sit outside this task's `### Targets` and the `plugin` layer. Reversible: a later `general`-layer edit can repoint them.
- Task 4: `standing_results` leaves out of `passed` a test that is open again, so that one test never counts both as passed and by a new result. Reversible: it is one filter, and no step of the flow reopens a committed pass.
- Task 4: a `PASS` whose test is no longer open moves to `passed` even when one of its files changed since, because the test is ticked and does not run again. Reversible: it is one condition.
- Task 5: `stop_dev_server` is a coroutine that takes the checkout root, the state directory and the branch, since Task 13 awaits it and the reader of `host/gate_round.py` is a coroutine; it has no caller yet, so its shape is reversible.
- Task 6: `NotStarted` carries the end of the log in a field of its own, `log`, beside `cause`, since Task 12 takes the two apart; it has no caller yet, so its shape is reversible.
- Task 6: `ensure_dev_server` takes a `DevServerRequest` with the worktree, state directory, branch, plugin directory and environment, and reads the command and the port seed from the run copy's configuration; it has no caller yet, so its shape is reversible.
- Task 6: an unusable `qa.portSeed` reads as `3001`, as an unusable `docs.root` reads as unset, and a `commands.devServer` that is not a string is a `RecordError`, as `commands.typecheck` is; one function each, so it is reversible.
- Task 7: a pointer is resolved against the parent of the round's folder, the form `plugin/agents/qa-tester.md` gives, and then against the folder itself, because a link relative to the index is as plain. Reversible: it is one entry of a loop.
- Task 8: `TesterPromptBuilder` takes `base_url` as a callable, because the server starts after the builder is made and a retry in a later call must read the recorded port. It has no caller yet, so it is reversible.
- Task 8: `TesterExecutor` takes `clean`, the machine-path cleaner, as `merged_index_text` does, because a refused return's cause can reach a committed question. It has no caller yet, so it is reversible.
- Task 8: a blocker's text is read from `TesterExecutor.blocker()`. It has no caller yet, so it is reversible.
- Task 11: `commit_test_pass` and `commit_test_findings` also refuse, as `Failed("agent", …)`, while a file of the results they commit differs from what its tester left and no commit holds it. The plan names only the UI-test index. Without this, an edit made while a question is open would be committed as the tester's. Reversible: one check, `_check_files`.
- Task 11: `conclude_test_round` refuses, as `Failed("agent", …)`, when no test failed and an open test has neither a result that counts nor a `blocked` one. The plan's "`passed` with no `FAIL` among the results" would tick `E` over a test whose result was dropped because its file changed. Reversible: one check in `_judge`.
- Task 11: `conclude_test_round` leaves a merged index alone that already holds the text to write, so a second run makes no copy of the run's own file. Reversible: one comparison.
- Task 12: `not_started_park` names the configured command by its key, `commands.devServer` in `devscene.config.json`, not by its value, since the planned signature has no command. Reversible: one sentence of `not_started_park.md`.
- Task 12: `error_park` takes `attempts` as one text per attempt, the log lines `NodeSessions.exhausted_attempts` returns. Reversible: one parameter that only Task 13 uses.
- Task 13: the stop `branch_gone` has the text of `function_failure_park`, since Task 12 gives it none. Its question says that an answer re-runs the push node, while the walk starts at `resolve`, whose drive publishes first. Reversible: one branch of `_question`.
- Task 13: a function node's `Interrupt` with neither an open question nor an answer starts at `resolve`, where the gates row answers `park`. It is left by a call killed before it wrote its question, and `park` would then wait for an answer nobody was asked for. Reversible: one condition in `_entry`.
- Task 15: the engine reads the mark of `E` from the ledger on disk and does not check that `HEAD` holds it, because only `tick` lets the run set it, and a fresh drive's setup row commits the ledger as it is on disk. Reversible: one condition in `_tests_marked_by_hand`.
- Task 15: "today's fault" for an open `E` in a headless drive is `UNOWNED_OPEN_ENTRY` with its text unchanged. Reversible: one message.
- Task 16: a hand-over at `E` with no open finding is a fault with one line, not a `next: E` without `findings:`. The engine never ends so. Reversible: one condition in `_done`.
- Task 18: the two runs that go from the task prompt past the gates with the QA phase on (`test_terminal_gates_agreement.py`, `test_terminal_closing_agreement.py`) now have a UI-test plan writer that finds no UI. The plan they had lists no tests in the readiness form, which the new row cannot read, and its text is asserted by user-review suites. The UI-test plan's reviewer therefore no longer goes out in these two cases; `test_terminal_task_agreement.py` and `test_terminal_reviews_agreement.py` still cover it. Reversible: one answer per suite.
- Task 18: in `test_terminal_observations_agreement.py` the session writes its notes while a gate round runs, since a run with no plan is no longer handed over at `E`. Notes written during the fixes are Task 23's. Reversible: one case.
- Task 18: a kill at the session's own fix of a finding is refused by `kill_at_commit`, because the stand-in commits it in the process of the case. A cut between two fixes is made by giving `drive_session` fewer `fixes` than findings. Reversible: one assertion.
- Task 20: the kill at `E` runs over a plan of one passing test, because `drive_session_until_killed` makes no fixes. Reversible: one case's plan.
- Task 22: In the first case the test commits the session's fix itself, with the page and the merged index alone, instead of through the session's wrapper. The wrapper takes every changed file, so the five changes would be gone before round 2. Reversible: it is one block of the new test file.
- Task 23: in the last case the first session's round is planted as its commit and its notes, with the recorded graph digest unchanged, so the run asks nothing about changed graphs. Task 20's suite proves that question. Reversible: one function of the new test file.
- Task 23: the fixes of round 1 are open with one of the two made, not with none. Reversible: one argument.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — (1) `## Errors` says `run` and `returned` hand over to the session only at a task run's open `E` or a round's open `R4`, and that the one run-copy script the host runs is `run-test-suite.sh` in an unsandboxed gate round. After this branch a task run is handed over at `E` only for the fixes of a failed round of interactive tests, once per failed round, and the host also runs the run copy's `commands.devServer` in a run typed in a terminal. (2) `## Records, and which one is the truth` lists the facts and rows of `run_engine` without the new `task_interactive_tests` row. Restate both through a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — `## Cores, forks and the single-owner rule` says the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`. After this branch it commits only the fixes of a failed round and their dispatch-additions record; the flow host commits each pass, each round's findings and the tick of `E`. The sentence on a user-review round stays true. Restate it through a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/plugin.md: the commit-step rule says that the session of a task run typed in a terminal commits for the interactive tests, the ledger's `E`. After this branch it commits only the fixes of a failed round and their dispatch-additions record; the flow host commits each passed test, each failed round's findings and the tick of `E`. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md: two sentences no longer hold. `## Shared code and constants` says a child process is started as one fixed argument vector with no shell, but the dev server is started from the adopter's configured command line through `bash -c`. `## Errors` calls the unsandboxed gate round the one exception to taking scripts from the main checkout, but in a typed run the dev server also runs from the run copy without a sandbox. The restatement would name the dev server's start as the exception to both. Follow-up: a supervised `/devscene:analyze` re-run on that document, or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md — `## Shared code and constants` says a child process is started as one fixed argument vector with no shell, but the dev server is started from the adopter's configured command line through `bash -c`. `## Errors` calls the unsandboxed gate round the one exception to taking scripts from the main checkout and says a task run hands over to the session at its open `E`; after this branch the dev server also runs from the run copy in a typed run, and the hand-over at `E` is only for the fixes of a failed round. `## Records, and which one is the truth` lists the rows of `run_engine` without `task_interactive_tests`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md — `## Cores, forks and the single-owner rule` says the session of a task run typed in a terminal commits for the interactive tests, the ledger's `E`. After this branch it commits only the fixes of a failed round and their dispatch-additions record; the flow host commits each passed test, each failed round's findings and the tick of `E`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/plugin.md → ## Cores, forks and the single-owner rule says the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`. That session now commits only the fixes of a failed round and their dispatch-additions record; the flow host commits the passes, the round's findings and the tick of `E`. Follow-up: a supervised /devscene:analyze plugin or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md → ## Errors names the unsandboxed gate round as the one exception to never running a script or path from the run copy, but `host/dev_server.py` now also runs the run copy's `commands.devServer`, and the plugin's `find-free-port.sh` and `poll-dev-server.sh`. In the same document, ## Shared code and constants says a child process is started with no shell, but the dev server is started through `bash -c`; and ## Errors says the run is handed over at a task run's open `E`, which now happens only after a failed round. Follow-up: a supervised /devscene:analyze devscene-flow-host or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md — `## Shared code and constants` says a child process is started as one fixed argument vector with no shell, and `## Errors` says a function's scripts come from the main checkout with an unsandboxed gate round as the one exception. The dev server's start in host/dev_server.py now runs the run copy's `commands.devServer` through `bash -c`, so both rules are false as written. Follow-up: restate them with /devscene:analyze devscene-flow-host or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md — `## Cores, forks and the single-owner rule` says the session of a task run typed in a terminal commits only for the interactive tests, the ledger's `E`. The flow host now commits the passed tests, the findings list and the tick of `E`; the session commits only the fixes of a failed round and their dispatch-additions record. Follow-up: restate it with /devscene:analyze plugin or a hand edit.
