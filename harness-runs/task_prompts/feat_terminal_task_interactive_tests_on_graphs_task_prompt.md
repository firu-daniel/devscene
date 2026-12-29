## Goal

Make the interactive tests of a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, run from a graph, so that the session only starts the tester it is told to start, passes on what it returns, and talks to the user.

Today the flow host drives such a run from its start to its end, except here. For the interactive tests the session follows long instruction documents: it starts the dev server and waits for it, picks each test, builds the tester's prompt, reads its return, commits each pass, puts a failed round's results together, has the findings fixed, tests again and stops the server. How well this goes depends on the session following the text, and after an interruption it has to work out by itself where it stood.

This branch moves everything but the fixes of a failed round.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. Steps that need no agent are the flow host's, and here these include starting and stopping the dev server and putting a round's results together. Each agent gets the prompt the flow host builds.
- 2026-12-09: a headless run skips the interactive tests, because browser tests cannot run inside its sandbox. Neither the dev server nor anything else the run wrote ever runs unsandboxed in a headless run. A session typed in a terminal has no sandbox, because the user is present, so the dev server runs without one there.
- 2026-12-09: the loop over the tests is a loop of its own, not a generalized form of the loop that implements tasks and fixes. It collects every result of a round before it decides, stops early only when the tester says that the run cannot proceed, and keeps track of the blocked tests.
- Tests run one at a time. Running them in parallel waits for a later feature.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` included, keep their session's instructions.
- 2026-12-29: the session goes on making the fixes of a failed round from its instructions, until a later branch moves them. The flow host hands the run over for them, and the session starts it again after the last one.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run's other parts included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps the old way of running the tests.

## Not this branch's work

- The fixes of a failed round, as decided above.
- The interactive tests of a user-review round typed in a terminal.
- Any change to what the tester does, to what it returns, or to how the dev server and the tests are configured.
- Interactive tests in a headless run.

## Done when

- A task run typed in a terminal goes from its last review through the interactive tests to its gates by itself. The user types nothing in between, also when a round fails, is fixed and is tested again.
- For the same UI-test plan and the same answers of the tester, the run leaves the same ticks, review files, commits and ledger entries as the session's steps leave today. The tests state each difference.
- Every tester is a sub-agent of the session the user typed the command in, and runs one test. No other agent session is started.
- Each round runs only the tests that are not ticked yet. A passing test is ticked and committed right after its result. A blocked test stays open, does not fail the round, and is tried again in the next round when there is one.
- A round fails when at least one of its tests failed. Its findings are then committed as one list, each finding once, and the session is told to fix them. After the last fix the next round starts. After the third failed round the user is asked, and this limit also holds when the run was interrupted in between.
- With no UI-test plan, with every test already ticked, or with the interactive tests turned off or marked skipped, no dev server and no tester is started, and the run goes on.
- The dev server runs only while tests run. No server the run started is left running when a round is over, while the user is asked something, or when the run stops. When the session was cut off during a test, the next start of the command leaves no second server of the run behind. A server or another process that the run did not start is never stopped.
- A dev server that does not start or does not answer, a tester that says the run cannot proceed, a tester whose returns cannot be read, and a commit or push that failed or was held are asked about in the terminal. The answer continues the run in the same session.
- A run that was interrupted at any step of the tests, started again, goes on from there: it repeats no test whose pass is committed and no round whose findings are committed, and commits nothing an interrupted tester left behind as another test's result. This also holds with a question open or answered, and for a branch on which a session had begun the tests in the way it does today.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run during the tests as they do in its other parts, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed by the flow host during the tests. The documentation lists the cases in which the run cannot tell the two apart.
- What went wrong in the tests reaches the committed improvement observations as it does today, once each, also when several sessions took part: a blocked test with its cause, a dev server that could not be checked, three or more rounds, and what the session notes while it makes the fixes.
- A headless run starts no dev server and no tester and marks open interactive tests as skipped, as today, also when it takes over a run whose session had begun them. After that a session leaves them skipped too.
- The flow's instructions hold what the session itself has to do, the fixes of a failed round included, and no longer describe steps the graph owns. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` and the user-review fix flow still find everything they do themselves.
- The other parts of a task run typed in a terminal, a docs catalog run and a user-review round typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the interactive tests of a task run typed in a terminal run, and that the fixes still follow the session's instructions.
