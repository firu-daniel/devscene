## Goal

Make the interactive tests of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, run from a graph, so that the session only starts the tester it is told to start, passes on what it returns, and talks to the user.

Today the flow host drives such a round from its start to its end, except here: after the UI-test plan update it hands the round over, and the session runs the interactive tests from long instruction documents. It starts the dev server, picks each test, builds the tester's prompt, reads its return, commits each pass, puts a failed round's results together, has the findings fixed, tests again, stops the server and ticks the ledger entry. How well this goes depends on the session following the text, and after an interruption it has to work out by itself where it stood. A task run typed in a terminal no longer works this way.

This branch moves everything but the fixes of a failed test round.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. Steps that need no agent are the flow host's, and each agent gets the prompt the flow host builds.
- 2026-12-09: a user-review round reuses the loop over the tests that a task run has. Tests run one at a time.
- 2026-12-09: a headless run skips the interactive tests. Neither the dev server nor anything else the run wrote ever runs unsandboxed in a headless run. A session typed in a terminal has no sandbox, because the user is present, so the dev server runs without one there.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` included, keep their session's instructions.
- 2026-12-29: the session goes on making the fixes of a failed test round, with their layer reviews, from its instructions, until a later branch moves them. The flow host hands the round over for them, and the session starts it again after the last one.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run's interactive tests included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps the old way of running the tests.

## Not this branch's work

- The fixes of a failed test round and their reviews, as decided above.
- Any change to what the tester does, to what it returns, or to how the dev server and the tests are configured.
- Any change to how the interactive tests of a task run and their fixes work.
- Interactive tests in a headless run.

## Done when

- A user-review round typed in a terminal goes from its UI-test plan update through the interactive tests to its gates by itself. The user types nothing in between, also when a test round fails, is fixed and is tested again.
- For the same UI-test plan and the same answers of the tester, the round leaves the same ticks, review files, commits and ledger entries as the session's steps leave today. The tests state each difference.
- Every tester is a sub-agent of the session the user typed the command in, and runs one test. No other agent session is started.
- Only tests that are not ticked are run. A passing test is ticked and committed right after its result. A blocked test stays open and does not fail the test round.
- The tests of a user-review round never overwrite, commit again or count as their own what the task run's tests or an earlier user-review round's tests left on the branch. This also holds when the last of those test rounds passed and so left no list of findings, and when an older list still has an open finding.
- A test round fails when at least one of its tests failed. Its findings are then committed as one list, each finding once, and the session is told to fix them. After the last fix the next test round starts.
- After the third failed test round of this user-review round, and after each later one, the user is asked before its findings are fixed. Failed test rounds of the task run or of an earlier user-review round do not count. The limit also holds when the run was interrupted in between.
- With no UI-test plan, with every test already ticked, or with the interactive tests turned off or marked skipped, no dev server and no tester is started, and the round goes on.
- The dev server runs only while tests run. No server the run started is left running when a test round is over, while the user is asked something, or when the run stops. When the session was cut off during a test, the next start of the command leaves no second server of the run behind. A process that the run did not start is never stopped.
- A dev server that does not start or does not answer, a tester that says the run cannot proceed, a tester whose returns cannot be read, a list that cannot be read, and a commit or push that failed or was held are asked about in the terminal. The answer continues the round in the same session, and never reaches another user-review round.
- A round that was interrupted at any step of the tests, started again, goes on from there: it repeats no test whose pass is committed and no test round whose findings are committed, and commits nothing an interrupted tester left behind as another test's result. This also holds with a question open or answered, and for a branch on which a session had begun the tests in the way it does today.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round during the tests as they do in its other parts, and the user is told how to go on.
- A newer review file added during the interactive tests waits until the current round is over, as today. An edit of the current review file during them is screened before the next agent starts, as in the round's other parts.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed by the flow host during the tests. The documentation lists the cases in which the run cannot tell the two apart, and says what the session's commits of the fixes still take.
- What went wrong in the tests reaches this round's committed improvement observations, once each, also when several sessions took part: a blocked test with its cause, a dev server that could not be checked, three or more failed test rounds, and what the session notes while it makes the fixes.
- At the end of the round the user is still told about each test left blocked, with its cause, and about a dev server that could not be checked, also when another session finishes the round.
- A headless run starts no dev server and no tester and marks open interactive tests as skipped, as today, also when it takes over a round whose session had begun them. After that a session leaves them skipped too.
- The flow's instructions hold what the session itself has to do, the fixes of a failed test round included, and no longer describe steps the graph owns. The supervised and semi-autonomous flows and `/devscene:branch-qa-test` still find everything they do themselves.
- The other parts of a user-review round typed in a terminal, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the interactive tests of a user-review round typed in a terminal run, and that the fixes still follow the session's instructions.
