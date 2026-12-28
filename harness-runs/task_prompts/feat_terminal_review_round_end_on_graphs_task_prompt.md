## Goal

Make the clarification digest and the end of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graphs as in a headless round, so that once the improvement observations are committed the flow host finishes the round, and its session only passes on questions and shows the user the result.

Today the flow host drives such a round until its improvement observations are committed, apart from the interactive tests. The session then follows instruction documents for the clarification digest, the completion check and the round's section of the run summary, and makes the commits and ledger ticks itself. A headless round does the same work from graphs and the flow host's code. Every change to these steps has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-28: `feat_terminal_task_closing_steps_on_graphs` built this for the closing steps of a task run, and the six `feat_terminal_review_round_…_on_graphs` branches built it for a round up to its improvement observations. These last steps of a round work the same way for the user, and reuse them.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run and of the earlier parts of a round included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a round typed in a terminal, with their fixes. The session goes on running those from its instructions, as today.
- The end-of-run checks of a round typed in a terminal. It still gets none, and the documentation goes on saying so, until a later branch adds them.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes its clarification digest, its completion check and its section of the run summary from the graphs a headless one walks, with their ledger entries.
- For the same branch and the same answers, both ways of running it leave the same digest, ticks, ledger entries and commits. The section of the run summary differs only where the two rounds themselves differed, and the tests state each such difference.
- No agent session is started for these steps.
- The user types nothing between the observations and the end of the round. A round typed again after its observations are committed goes on in the same way.
- At the end the user is shown the round's own section of the summary and the optional next round, and is told when the digest or the summary could not be written, committed or pushed. What only the session knows of the interactive tests and tells the user at the end today, such as the cause of a blocked test, still reaches the user, also when another session finishes the round.
- The digest and the summary are best-effort as in a headless round: a failure of one ends neither the round nor the steps after it.
- Whatever a headless round would park on in these steps is asked in the terminal: a completion check that fails, a step that failed outright, and a ledger commit or a push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round.
- A round that was interrupted at any of these steps, started again, goes on from there. It repeats no committed step, passes over no step whose work was not committed, and commits nothing an interrupted step left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A finished round that is started again repeats no committed step and says that it is finished.
- A newer review file that arrives before the round is finished waits until it is, also when a question is answered or the command is typed again. The older round's digest and summary are not lost, the user is shown the section of the round that ended, and typing the command after that starts the newer round. The documentation says which round goes on in each case.
- STOP, the global kill switch and PAUSE stop the round in these steps as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the digest and the summary as in any other file. The documentation lists the cases in which the run cannot tell the two apart. An edit of a review file or of the task prompt is still screened, and then treated as today.
- What went wrong in these steps reaches the round's improvement observations as in a headless round, and nothing is recorded twice.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes still find everything they do themselves, and so do the supervised and semi-autonomous flows. No command, instruction or script function that only the session's way of doing these steps used is left, and nothing in the repository still offers or describes one.
- A round up to its improvement observations, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how a user-review round typed in a terminal ends, and that the interactive tests are the one part that still follows the session's instructions.
