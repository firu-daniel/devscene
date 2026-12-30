# Series analytics: every run phase on graphs, in build order (#504)

All 81 items are ticked and merged into `dev`. The issue itself is still open.

## Branches merged by the program manager

**The program manager merged 90 branches into `dev`: 46 series items and 44 `chore_*` follow-ups of its own.**

- **First:** #672 `feat_docs_target_list`, 2026-12-19.
- **Last:** #828 `chore_rerender_after_review_round_test_fixes`, 2026-12-30. The last series item was #827, the same morning.
- **Merged without it, 35 items:**
  - 33 before the loop started, from #509 (2026-12-02) to #657 (2026-12-17).
  - #766, the macOS watcher change, by hand on 2026-12-25 while the loop waited for it.
  - #801, the docs phase of a typed review round, on 2026-12-28 while the loop was stopped. The loop's log also lists #801 as merged, so it shows 91 merges, but that line was written two hours after the real merge.
- **Also merged into `dev` in the same period:** #668 funding research, #701 GuardScene security research, #703 security overview and `SECURITY.md`, #735 Run gates git and parallel tests, #793 flow host tests on five workers, #813 edit with the file tools and check after the edits, #814 the December RagScene rulings.

GitHub shows the same account for every merge. "By hand" therefore rests on the times, the loop's log and the pull request descriptions.

## Major deviations

This part covers the whole series. Items the program manager did not merge are marked "merged by hand".

**No item was left unbuilt. Thirteen points are worth your review; the first three can lose work or hide a known failure.** Most are decisions that a run or the program manager took and recorded, without a confirmation from you on file. "Today" means read in the code or documentation on `dev`; nothing was run to test it.

In the paths below, `host/` is `devscene-flow-host/src/devscene_flow_host/host/`.

### Worth your review

1. **A headless run can discard or commit your uncommitted edits, with no copy** (#689 to #730, #768 to #827). The prompts asked that a run stops when it finds a modified file it did not write. After an interrupted step, a headless run instead treats the files that step may have touched as its own; after an interrupted fix, that means every file. It then restores them or commits them.
   - **Why and who:** otherwise every interruption would need a person. The program manager decided it on 2026-12-20 for review rounds, and later prompts left headless runs as they were.
   - **Today:** this holds when you edit inside a run's checkout, also when a headless run takes over from a typed session. A typed session asks first or keeps a copy in most cases. Keeping a copy in headless runs too would remove most of the risk. (`host/engine_run.py:854-907`; `docs/cli.md:614-630`)

2. **A headless run that takes over from a typed session hides interactive test failures already found** (#817, #821, #824, #827). You decided that headless runs skip the interactive tests. The program manager's prompts extended that to a takeover in the middle of their fixes.
   - **Today:** the run goes on to the gates and can finish with the known findings unfixed. Its summary says the tests were skipped and tells you to run `/devscene:branch-qa-test`, but not that a test round had failed. (`docs/cli.md:621`; `devscene-run-report/src/devscene_run_report/render/run_summary.py:188-193`)

3. **A newer review file can abandon the open work of the older round** (#790 to #810). Later prompts asked that rounds do not mix and that the newer file waits.
   - **Today:** a typed round makes it wait only after its fixes are done. Before that, answering a question or typing the command again starts the newer round, and the older round's open fixes are not made. A headless run never waits. The run documented this and the program manager judged it no gap. (`docs/cli.md:824-833`; `host/engine_run.py:1048-1061`)

4. **The macOS gate sandbox is in use, but its isolation was never measured** (#576, merged by hand). Six checks by hand were asked for: refused writes, network, credentials, and so on. You deferred them on 2026-12-10, and all six (`SG1` to `SG6`) are still owed.
   - **Today:** headless gate rounds on macOS run through it when the sandbox is on. The checks are not in the issue's list of checks after the series, so they are easy to forget. (`docs/sandbox-verification.md` §11; `docs/sandbox-record.md:305`)

5. **A review round takes over the documents an earlier run left open** (#672, #728, #730). You decided on 2026-12-18 that a round surveys what changed since the last survey "and never resumes an earlier run's list".
   - **Today:** the earlier run's open documents move into the new run's list and are written there, because otherwise they might never be. The run's plan chose this, and the program manager later adopted it. No report we read names the conflict with your wording. (`host/docs_target_edits.py:173-200`)

6. **A docs catalog run can now stop with a question** (#740). You decided on 2026-12-21 that this run "still never parks to ask".
   - **Today:** it stops when a configured end-of-run check still fails or cannot run. The program manager read your decision as covering only claims the writer cannot verify. This needs a yes or no from you. (`host/drive_end.py:87`; `host/end_of_run_step.py:184-207`)

7. **A failed push does not ask you, although the prompts said it would** (#771 to #827). The prompts listed a failed push among the questions of a typed run.
   - **Today:** a push asks only when it is refused, when it is held for a workflow file, or when the remote branch is gone. An ordinary failure, such as a lost connection, is recorded, and the commits go out with the next push. When the last push fails too, the run can still end as completed. On this machine the commits stay in the run copy. In a GitHub job they are lost, and the pull request is still marked ready. `docs/cli.md` said otherwise on three lines; #829 corrected them and added "When a push fails". (`host/planning_functions.py:215-230`)

8. **Some review observations are no longer reported** (#711, #714, #804, #827). Nobody reports any more that two reviewers raised the same finding, that one kind of defect came up in several units, or that a later finding was a repeat.
   - **Why and who:** a script cannot judge whether two findings are the same. The program manager decided it for headless rounds, then for typed ones. It matters only if you used these notes to improve the harness. (`docs/flow-graph-walker.md:2180`)

9. **The machine-path check misses two cases** (#681, #682). It should find every path under the home directory. It does not read symbolic links, and it does not count a home directory inside a longer path. A binary file with a hit is reported but never rewritten, so it stops every run until a person removes it.
   - **Who:** the run declined these cases with reasons, and the program manager accepted. (`scripts/lib/machine-paths.mjs:98-109`, `:131-150`)

10. **A question can be missing from a round's clarification digest** (#714). Questions are matched by number, and numbering can restart at 1 when a run's copy is made again. A new question whose number is already in the digest is then left out.
    - **Who:** the program manager found this by reading the code and left it. It has not been seen to happen, and we found no issue for it. (`host/clarification_digest.py:62-75`)

11. **One document that cannot be written or committed stops a whole docs catalog run** (#737, #740). The original item did not say what should happen.
    - **Today:** the entry stays open, the run is recorded as paused, and every later document waits, on every resume, until someone fixes the cause. In a task run or a review round, a failed document is closed with its cause and the run continues. The program manager decided it. (`host/next_catalog_entry.py`)

12. **A dev server can stay running after a session is closed** (#817). The prompt asked that nothing is left running when a run stops.
    - **Today:** when the session closes while a tester is out, the server runs until you type the command again. A headless run that takes over does not stop it. The run stops only processes it can prove are its own. (`docs/cli.md:621`)

13. **An unreadable main configuration leaves waiting runs waiting, with no notification** (#757). The prompt asked that a launch whose driver cannot start is recorded as failed, with one notification.
    - **Today:** a parked, paused or refused run is left as it is and continues once the file is repaired. The only sign is a line in `watcher.log`. The run decided it, because waiting loses nothing. (`docs/watcher.md:363`)

### Settled

Decided by you, written into the prompt before the run, or low in effect. Listed so you can object.

14. **A change to a workflow file still fails a GitHub job** (#753). You decided that such a run waits for a push by hand. That works for local runs only, because nobody can push from a job's checkout. The program manager made the exception. (`host/push_points.py:102-112`)
15. **Interactive tests are skipped on every headless launch, also with the sandbox turned off** (#565, merged by hand). The sandbox is the stated reason, but the skip depends on how the run was started. The run chose this and the series issue records it. (`scripts/autonomous-watcher.sh:3216-3231`)
16. **Stopping a gate round is best effort** (#571, #576, #587, merged by hand). By your decision, a process that leaves the round's group on macOS can outlive the stop. It stays inside the sandbox. (`docs/sandbox-record.md:299`)
17. **A docs list that cannot be read no longer stops a run** (#749). The run goes on without those documents, and the cause is in its log and observations. The program manager decided it because the docs phase is best effort. (`host/docs_survey_step.py:421-430`)
18. **More launches are refused than the prompt asked** (#757). A new task on a branch name whose old run is finished is refused; it would otherwise have read as completed with nothing done. (`scripts/autonomous-watcher.sh:3887-3902`)
19. **Your typed answers reach a reviewer without the untrusted-data markers** (#551, merged by hand). You chose this. The shared rule on untrusted input still asks for the markers, so the two texts disagree. (`plugin/instructions/plan_orchestration_instructions_core.md:270`)
20. **Saved copies of a graph's position after each commit were never built** (#517 to #524, merged by hand). They were a lead, put off to a later item that never took them up. A lost position is rebuilt from the run's ledger. (`host/engine_run.py:345`)

## How the series ran

**Much of what the series built has only been tested with stand-ins, and three process gaps are likely to come back.**

- **Never exercised by a real run:** the last 19 items the program manager ran (#764 to #827, #801 included) move the runs typed in a terminal onto graphs. Their tests use planted agents, servers and answers. This repository also has `phases.qa`, `phases.docs` and `phases.parity` off, so its own runs never reach the interactive tests, the documentation phase or the parity review.
- **Owed, and missing from the issue's own list:** the macOS sandbox checks `SG1` to `SG6` (point 4).
- **The 300-point limit was not enforced.** The program manager should split a larger item, but 18 of the 47 items it ran (#801 included) were planned above 300 points, up to 510 (#817). Its estimates were often too low, and nothing stopped a run whose plan went over.
- **A flaky test can be closed without a fix.** A gate finding is closed when its test passes once on its own. In #768 the finding was a real race: it was closed, failed the next round again and cost about 44 minutes. The race is fixed; the rule is unchanged. (`plugin/instructions/unit_loop_core.md:270`)
- **One cause became 124 gate findings** (#821). The test fix plan makes one finding per failing test, also when it suspects one cause. The run fixed 17 with agents; by your decision the other 107 were ticked by hand, and the next round passed.

## Last 10 runs, oldest first

**The last ten runs cost $71 to $139 each at API prices and spent about 42% of their working time in Run gates.**

| PR | Branch | Points | Total tokens | Output tokens | Tokens per point | API cost | Run gates | Without gates | Gate rounds |
|---|---|---|---|---|---|---|---|---|---|
| #790 | `feat_terminal_review_round_fixes_on_graphs` | 360 | 83,637,472 | 876,212 | 232,326 | $105.00 | 1h 32m | 4h 02m | 1 |
| #795 | `feat_terminal_review_round_ui_test_plan_on_graphs` | 285 | 71,287,722 | 711,744 | 250,132 | $94.02 | 2h 02m | 2h 03m | 1 |
| #798 | `feat_terminal_review_round_run_gates_on_graphs` | 345 | 92,751,839 | 987,676 | 268,846 | $116.59 | 2h 33m | 4h 02m | 1 |
| #804 | `feat_terminal_review_round_statistics_and_observations_on_graphs` | 390 | 106,989,143 | 1,185,149 | 274,331 | $139.37 | 3h 42m | 3h 56m | 2 |
| #807 | `feat_terminal_review_round_end_on_graphs` | 395 | 106,246,202 | 1,040,234 | 268,978 | $134.57 | 1h 52m | 3h 39m | 1 |
| #810 | `feat_terminal_review_round_end_of_run_checks` | 248 | 53,880,965 | 456,211 | 217,262 | $70.64 | 1h 54m | 1h 26m | 1 |
| #817 | `feat_terminal_task_interactive_tests_on_graphs` | 510 | 112,021,716 | 1,166,897 | 219,650 | $137.10 | 1h 50m | 4h 28m | 1 |
| #821 | `feat_terminal_task_interactive_test_fixes_on_graphs` | 295 | 107,291,110 | 973,586 | 363,699 | $126.93 | 4h 31m | 2h 21m | 2 |
| #824 | `feat_terminal_review_round_interactive_tests_on_graphs` | 415 | 112,315,280 | 1,034,942 | 270,639 | $131.79 | 2h 00m | 3h 18m | 1 |
| #827 | `feat_terminal_review_round_interactive_test_fixes_on_graphs` | 385 | 100,441,044 | 905,349 | 260,886 | $118.83 | 2h 02m | 3h 24m | 1 |
| | **Series total** (79 items; times: 57 items) | 19,704 | 7,538,856,499 | 55,358,548 | 382,605 | $6,722.10 | 97h 03m | 139h 02m | 116 |

**Notes**

- **API cost** is what a run would cost at API prices, not what a subscription was charged.
- **#801 is not a row**, because the program manager did not merge it. It is in the series total: 375 points, 84,962,780 tokens, $111.25, 3h 33m in gates over 2 rounds, 2h 49m without them.
- **The total covers 79 of the 81 items.** Missing are #593, which ran from a terminal session and has no run analytics (its 70 points are left out), and #766, made by hand with no story plan.
- **The two times cover 57 items.** They are `n/a` for the 22 other runs, merged before or with #605, because the time those runs were stopped was not recorded.
- **Six early runs also had user-review rounds** (#509, #512, #530, #536, #541, #571). Their tokens, cost and 8 of the 116 gate rounds include those rounds, but their points do not.
- **Checked against a second source:** for #798 and #817, tokens and cost match the raw session logs, and the gate times are within 16 seconds of the recorded gate durations.

**Trend**

- **A single gate round takes longer.** For runs that passed in one round, the median went from 60 minutes (15 runs, #737 to #790) to 120 minutes (7 runs, #795 to #827).
- **A failed round is the main extra cost in time.** The two runs in the table with a second round spent 3h 42m and 4h 31m in gates; the other eight spent 1h 32m to 2h 33m.
- **Tokens per point fell much more than cost per point.** The first 18 items used about 833,000 tokens and $0.40 per point; the ten runs above used about 261,000 tokens and $0.32. The fall was not steady, and we did not establish its cause.

## After the series: checks by the user

**Eight checks are left to you, before any of this reaches `main`; the issue marks none as done.** They are copied from the series issue, in its order and words. The macOS sandbox checks of point 4 are not among them.

_Decided 2026-12-19 (user):_ these run once every item above is merged and before any of it reaches `main`. They do not hold up the series, so the program manager does not park for them.

- A user-review round on the driver. _Added 2026-12-23 (program manager):_ make one on the branch of the docs-on task run below, with `phases.docs` still on, because only a second run on a branch walks **Docs survey since the last one** and **Docs phase for a round**.
- A docs catalog run, and a task run with `phases.docs` on (the `harness-gate12` run **Docs phase on the driver** owes). _Added 2026-12-25 (program manager):_ also a docs catalog run typed in a terminal, in a repository with `phases.docs` on and an end-of-run check configured, with one question answered live.
- A run with the sandbox turned off (`sandbox.optOut`): a gate round that fails, its test fix and the next round, all on the driver. _Added 2026-12-24 (program manager)._
- `phases.docs` turned off during a docs-on run, answered each way (with the documents and without them). _Added 2026-12-24 (program manager)._
- A local run that commits a change under `.github/workflows/`: it parks, stays parked, and continues to its end after a push by hand and an answer. _Added 2026-12-24 (program manager)._
- A local launch refused because the driver's environment is missing, then resumed with `/devscene:branch-resume` once the environment is rebuilt. _Added 2026-12-25 (program manager)._
- A GitHub job on the driver, on `harness-gate12`; none has run yet (`docs/remote-execution.md`).
- The autonomous flows typed in a terminal, QA included, and one semi-autonomous run to confirm it still works as before. _Added 2026-12-25 (program manager):_ in the typed task run, answer one question live and edit one plan file while the reviewers are out. During its implementation, also keep one changed file of your own uncommitted, and close the session once while an implementer is at work, then type the command again. _Added 2026-12-26 (program manager):_ go on through its reviews, with `phases.parity` on, which this repository's own is not. Answer one reviewer's question live, and before a review starts, change its index file and see that the run asks about it. _Added 2026-12-26 (program manager), after `feat_terminal_task_run_gates_on_graphs`:_ go on through its gates, with a round that fails and one that takes longer than five minutes, and keep a changed file of your own uncommitted during both. _Added 2026-12-26 (program manager), after `feat_terminal_task_docs_phase_on_graphs`:_ go on through its documentation phase, in a repository with `phases.docs` on, which this repository's own is not. While the first document is being written, edit another document the target list names, and see that the run asks about it. _Added 2026-12-26 (program manager), after `feat_terminal_task_closing_steps_on_graphs`:_ go on to its end, with an end-of-run check configured that fails once and is fixed. Change the statistics file by hand before its step and see that the run asks about it, and see that a problem met in the interactive tests is in the committed improvement observations. _Added 2026-12-27 (program manager), after `feat_terminal_review_round_planning_on_graphs`:_ then type a user-review round on the same branch. Answer one of the plan writer's questions live, and edit the review file while the plan's reviewers are out and see that it is screened again. See that the session goes on from the committed plan to the fixes by itself. _Added 2026-12-27 (program manager), after `feat_terminal_review_round_fixes_on_graphs`:_ go on through its fixes. Keep a changed file of your own uncommitted, answer one implementer's question live, and close the session once while a reviewer is at work, then type the command again. See that the session goes on after the last fix by itself. _Added 2026-12-27 (program manager), after `feat_terminal_review_round_ui_test_plan_on_graphs`:_ go on through its UI-test plan update, in a repository with `phases.qa` on, which this repository's own is not. Change the plan's index by hand before the last fix is committed and see that the run asks about it, and answer one question of its agent live. See that the session goes on to the interactive tests by itself. _Added 2026-12-27 (program manager), after `feat_terminal_review_round_run_gates_on_graphs`:_ go on through its interactive tests and its gates, with a gate round that fails and one that takes longer than five minutes, and keep a changed file of your own uncommitted during both. Add a newer review file during the interactive tests and see that it waits until the gates have passed. See that the session starts the gates by itself after the tests, and goes on by itself after the gates. _Added 2026-12-28 (program manager), after `feat_terminal_review_round_docs_phase_on_graphs`:_ go on through its documentation phase, in a repository with `phases.docs` on, which this repository's own is not. While the first document is being written, edit another document the round's section of the target list names, and see that the run asks about it. Add a newer review file then too, and see that it waits until the phase is over. See that the session goes on to the closing steps by itself. _Added 2026-12-28 (program manager), after `feat_terminal_review_round_statistics_and_observations_on_graphs`:_ go on through its statistics and observations. Change the statistics file by hand before its step and see that the run asks about it, and see that a problem met in the round's interactive tests is in the committed improvement observations. See that the session goes on to the clarification digest by itself. _Added 2026-12-29 (program manager), after `feat_terminal_review_round_end_on_graphs`:_ go on to the round's end, with one interactive test left blocked. Change the run summary by hand before its step and see that the run asks about it. Add a newer review file during the closing steps and see that it waits. At the end, see that the session shows the round's section word for word, the blocked test with its cause, and the file that waits, and that typing the command again starts that file's round. _Added 2026-12-29 (program manager), after `feat_terminal_review_round_end_of_run_checks`:_ have an end-of-run check configured that fails once and is fixed, and see that the round goes on to it by itself. Keep a changed file of your own uncommitted when the fix is due, and see that the run asks about it. Add the newer review file beside that question, and see that it waits until the checks have passed and that the session shows what they fixed. _Added 2026-12-29 (program manager), after `feat_terminal_task_interactive_tests_on_graphs`:_ in the typed task run, with `phases.qa` on and the project's real dev server, see that the call that ends the reviews goes on to the first tester by itself. Have another program listen on the first port and see that it is left alone. Have one test fail, one be blocked and one pass, and see that the round's findings are fixed and the next round starts by itself. Close the session once while a tester is out, type the command again, and see that the old server is stopped before a new one starts. Break `commands.devServer` once and answer the question. After the tests, see that no process of the server is left. _Added 2026-12-29 (program manager), after `feat_terminal_task_interactive_test_fixes_on_graphs`:_ in the same task run, have a failed round with at least two findings, one of them over two layers, and see that they are fixed one by one with no dev server running. Keep a changed file of your own uncommitted, and see that no fix commits it. Answer one implementer's question live. Close the session once while the second finding's implementer is out, type the command again, and see that only that finding is fixed again. Have one finding closed without a fix, and see that the committed improvement observations name it with its cause. _Added 2026-12-30 (program manager), after `feat_terminal_review_round_interactive_tests_on_graphs`:_ in the typed user-review round, on the branch whose task run had failed test rounds, see that the call that ends the UI-test plan update goes on to the first tester by itself, and that the round's results go into a new folder and leave the older ones as they were. Have one test fail and one stay blocked. Close the session once while a tester is out, type the command again, and see that the old server is stopped before a new one starts. See that the round's end names the blocked test. _Added 2026-12-30 (program manager), after `feat_terminal_review_round_interactive_test_fixes_on_graphs`:_ in the same round, have the failed test round leave at least two findings, one of them over two layers. See that each is fixed, reviewed in each layer and committed by itself with no dev server running, and that the next test round then starts by itself. Keep a changed file of your own uncommitted, and see that no fix commits it. Answer one implementer's question live. Close the session once while the second finding's reviewer is out, type the command again, and see that only that finding is fixed again. Have one finding closed without a fix, and see that the committed improvement observations name it with its cause.
