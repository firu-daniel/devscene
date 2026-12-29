## Goal

Make the fixes of a failed round of interactive tests in a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, run from a graph, so that the flow host drives the whole run and the session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host runs the tests, commits a failed round's findings as one list, and then hands the run over. The session has the findings fixed by following long instruction documents, and starts the flow host again after the last one. The run depends on the session coming back. Its commits also take every changed file in the repository, the user's own included, which the flow host's fixes in the other parts of the run do not do without asking.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. Steps that need no agent are the flow host's, and each agent gets the prompt the flow host builds.
- 2026-12-09: these fixes use the loop that already implements tasks and fixes findings. Only the loop over the tests is a loop of its own.
- In a task run these fixes are not reviewed one by one, as today.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` included, keep their session's instructions.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run's other fixes included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps the old way of making the fixes.

## Not this branch's work

- The interactive tests of a user-review round typed in a terminal, and their fixes.
- Any change to how the tests themselves run, to what the tester does or returns, or to how a round is counted.
- Interactive tests or their fixes in a headless run.

## Done when

- A task run typed in a terminal goes from a failed round of interactive tests through its fixes to the next round, and on to the gates, by itself. No call hands the run over to the session before the run is over.
- For the same list of findings and the same answers of the agents, the run leaves the same ticks, commits and ledger entries as the session's steps leave today. The tests state each difference.
- Every agent that makes a fix is a sub-agent of the session the user typed the command in. No other agent session is started.
- Each finding of the list is fixed, ticked and committed on its own, in the order of the list. The next round starts after the last one, and no dev server runs while findings are fixed.
- After the third failed round, and after each later one, the user is asked before that round's findings are fixed, as today. An answer has them fixed. Ending the tests from that question works as today.
- An agent's question or blocker, a workflow change that has to be applied by hand, a list that cannot be read, and a commit or push that failed or was held are asked about in the terminal. The answer continues the run in the same session, and an answer to an agent's question reaches the agent that works on that finding.
- A run that was interrupted at any step of the fixes, started again, goes on from there: a finding whose fix is committed is not fixed again, and what an interrupted agent left is not committed as another finding's fix. This also holds with a question open or answered, and for a list of which a session had already fixed some findings in the way it does today.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run during these fixes as they do during its other fixes, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's is treated during these fixes as it is during the run's other fixes. The documentation lists the cases in which the run cannot tell such a change from its own, and no longer says that these fixes take every changed file.
- A finding closed without a fix reaches the committed improvement observations with its cause, once, also when several sessions took part. What a session had already noted about earlier fixes of the same run is not lost.
- A headless run starts no fix of these findings and marks open interactive tests as skipped, as today, also when it takes over a run in the middle of such fixes. After that a session leaves them skipped too.
- The instructions of a task run typed in a terminal hold only what its session itself has to do, and no longer describe how to fix the findings of a round. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` and the user-review fix flow still find everything they do themselves.
- The other parts of a task run typed in a terminal, a docs catalog run and a user-review round typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how these fixes run, and nothing still says that the session of a task run makes them.
