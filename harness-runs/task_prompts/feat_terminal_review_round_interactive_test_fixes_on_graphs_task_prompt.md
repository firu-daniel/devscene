## Goal

Make the fixes of a failed round of interactive tests in a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, run from a graph, so that the flow host drives the whole user-review round and the session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host runs the tests, commits a failed test round's findings as one list, and then hands the user-review round over. The session has each finding fixed and reviewed by following long instruction documents, and starts the flow host again after the last one. The round depends on the session coming back. Its commits also take every changed file in the repository, the user's own included, which the round's other fixes do not do without asking. A task run typed in a terminal no longer works this way.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. Steps that need no agent are the flow host's, and each agent gets the prompt the flow host builds.
- 2026-12-09: these fixes use the loop that already implements tasks and fixes findings. Only the loop over the tests is a loop of its own.
- In a user-review round each of these fixes is reviewed layer by layer, as today. In a task run they are not.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows, `/devscene:branch-qa-test` included, keep their session's instructions.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run's fixes of its interactive tests and of a user-review round's other fixes included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- 2026-12-30: two observations that only a session's judgement can make about these fixes are dropped: that two reviewers raised the same finding, and that the same kind of finding came up in three or more units. The flow host makes neither for the round's other fixes.
- This work is unreleased. No fallback or setting keeps the old way of making the fixes.

## Not this branch's work

- Any change to how the interactive tests themselves run, to what the tester does or returns, or to how a test round is counted.
- Any change to how a task run's interactive tests and their fixes work.
- Interactive tests or their fixes in a headless run.

## Done when

- A user-review round typed in a terminal goes from a failed test round through its fixes to the next test round, and on to the gates, by itself. No call hands the round over to the session before the round is over.
- For the same list of findings and the same answers of the agents, the round leaves the same ticks, review files, commits and ledger entries as the session's steps leave today. The tests state each difference.
- Every agent that makes or reviews a fix is a sub-agent of the session the user typed the command in. No other agent session is started.
- Each finding of the list is fixed, reviewed in each layer it names, ticked and committed on its own, in the order of the list. The next test round starts after the last one, and no dev server runs while findings are fixed.
- A fix whose review finds something to correct goes back to its implementer with that review. A fix that keeps failing its review in one layer is asked about after as many reviews as the round's other fixes are.
- The reviews of these fixes never overwrite, or count as, those of another test round, of the task run or of an earlier user-review round.
- After the third failed test round of this user-review round, and after each later one, the user is asked before its findings are fixed, as today. An answer has them fixed. Ending the tests from that question works as today.
- An agent's question or blocker, a workflow change that has to be applied by hand, a list that cannot be read, and a commit or push that failed or was held are asked about in the terminal. The answer continues the round in the same session. An answer to an agent's question reaches the agent that works on that finding, and never a finding of another test round or of another user-review round.
- A round that was interrupted at any step of these fixes, started again, goes on from there: a finding whose fix is committed is not fixed again, the failed reviews of an interrupted fix still count, and what an interrupted agent left is not committed as another finding's fix. This also holds with a question open or answered, and for a list of which a session had already fixed some findings in the way it does today.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round during these fixes as they do during its other fixes, and the user is told how to go on.
- A newer review file added during these fixes waits until the current round is over, as today. An edit of the current review file during them is screened before the next agent starts, as in the round's other fixes.
- The command works in a run copy and in the main checkout. A change of the user's is treated during these fixes as it is during the round's other fixes. The documentation lists the cases in which the round cannot tell such a change from its own, and no longer says that these fixes take every changed file.
- What went wrong in these fixes reaches this round's committed improvement observations, once each, also when several sessions took part: a fix that needed three or more reviews, reviews that changed nothing, a commit that held no work, and a finding closed without a fix, with its cause. What a session had already noted about earlier fixes of the same round is not lost.
- At the end of the round the user is told what they are told today, and nothing of it depends on a file that only the session writes.
- A headless run starts no fix of these findings and marks open interactive tests as skipped, as today, also when it takes over a round in the middle of such fixes. After that a session leaves them skipped too.
- The instructions of a user-review round typed in a terminal hold only what its session itself has to do, and no longer describe how to fix the findings of a test round. The supervised and semi-autonomous flows and `/devscene:branch-qa-test` still find everything they do themselves.
- The other parts of a user-review round typed in a terminal, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how these fixes run, and nothing still says that the session of an autonomous flow typed in a terminal makes them.
