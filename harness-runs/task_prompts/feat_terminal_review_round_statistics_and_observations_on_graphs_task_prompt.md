## Goal

Make the branch statistics and the improvement observations of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graphs as in a headless round, so that from the end of the documentation phase until the observations are committed its session only starts the agent it is told to start, passes on what it returns, and talks to the user.

Today the flow host drives such a round until its documentation phase is over, apart from the interactive tests. The session then follows instruction documents through the closing steps. For these two steps it starts the statistics agent, fetches what the flow host noticed, works out from committed files what else went wrong in the round, writes the observations, and makes the commits and ledger ticks itself. A headless round does the same work from graphs and the flow host's code. Every change to these steps has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-19: agents do not report observations in their returns.
- 2026-12-27: `feat_terminal_task_closing_steps_on_graphs` built this for the closing steps of a task run, and the five `feat_terminal_review_round_…_on_graphs` branches built it for a round up to the end of its documentation phase. These two steps of a round work the same way for the user, and reuse them.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run and of the earlier parts of a round included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a round typed in a terminal, with their fixes. The session goes on running those from its instructions, as today.
- The clarification digest, the completion check, the round's section of the run summary and the end of the round. The session goes on with those from its instructions, as today, until a later branch moves them. The end-of-run checks come with that branch.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes its branch statistics and its improvement observations from the graphs a headless one walks, with their ledger entries.
- For the same branch and the same agent answers, both ways of running it send the statistics agent the same prompt and leave the same statistics, ticks, ledger entries and commits. The improvement observations differ only where the two rounds themselves differed, and the tests state each such difference.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the documentation phase and the statistics, or between the observations and the step after them. With the documentation phase turned off, the round goes from the gates to the statistics in the same way. The session finds what it needs for the rest of the round, on a fresh round and on a resumed one.
- The round's improvement observations hold what a headless round would record of the same events, from every part of the round the flow host drove, however many calls, stops and sessions it took. What went wrong in the interactive tests still reaches them, and so does everything the session works out from the round's committed files today. Nothing is recorded twice, and nothing of the task run or of another round is recorded as this round's.
- The session no longer needs a call of its own to fetch what the flow host noticed, and nothing in the repository still offers or describes one.
- The two steps are best-effort as in a headless round: a failure of one ends neither the round nor the steps after it, and the user is told about it.
- Whatever a headless round would park on in these steps is asked in the terminal: a step that failed outright, and a ledger commit or a push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round.
- A round that was interrupted at either step, started again, goes on from there. It repeats no committed step, passes over no step whose work was not committed, and commits nothing an interrupted step left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose observations are committed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- A newer review file that arrives during these steps does not mix the two rounds, also when a question is answered or the command is typed again, and the older round's statistics and observations are not lost. The documentation says which round goes on in each case.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the statistics and the observations files as in any other file. The documentation lists the cases in which the run cannot tell the two apart. An edit of a review file or of the task prompt is still screened before an agent works from it, and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes, the clarification digest and the end of the round, its closing summary included, still find everything they do themselves, and so do the supervised and semi-autonomous flows.
- A round up to the end of its documentation phase, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the statistics and the observations of a user-review round typed in a terminal run, and which parts of the round still follow the session's instructions.
