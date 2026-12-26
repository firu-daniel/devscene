## Goal

Make the closing steps of a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graphs as a headless run, and apply the configured end-of-run checks at its end, so that after the documentation phase its session only starts the agent it is told to start, passes on what it returns, and talks to the user.

Today the flow host drives such a run until its documentation phase is over. The session then follows long instruction documents for the branch statistics, the improvement observations, the clarification digest, the completion check and the run summary, and makes the commits and ledger ticks itself. A headless run does the same work from graphs and the flow host's code, and then applies the repository's end-of-run checks, which a typed task run does not get. Every change to these steps has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-19: agents do not report observations in their returns.
- 2026-12-25: a run typed in a terminal gets the end-of-run checks too, from the branch that moves its end onto the graphs. For a task run that is this branch.
- 2026-12-26: `feat_terminal_task_docs_phase_on_graphs` and the four `feat_terminal_task_…_on_graphs` branches before it built this for a task run up to the end of its documentation phase, and `feat_terminal_docs_run_on_graphs` built it for a docs catalog run, its end-of-run checks included. The closing steps work the same way for the user, and reuse them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a task run typed in a terminal, with their fixes. The session goes on running those from its instructions, as today, until a later branch moves them.
- The user-review fix flow typed in a terminal, its closing steps included. It still gets no end-of-run checks.
- Any change to what a headless run does.

## Done when

- A task run typed in a terminal takes its branch statistics, improvement observations, clarification digest, completion check and run summary from the graphs a headless one walks, with their ledger entries, and then applies the configured end-of-run checks and their fixes.
- For the same branch and the same agent answers, both ways of running it send the statistics agent the same prompt and leave the same statistics, digest, ticks, ledger entries, end-of-run fixes and commits. The improvement observations and the run summary differ only where the two runs themselves differed, and the tests state each such difference.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the documentation phase and the end of the run. With the documentation phase turned off, the run goes from the gates to the closing steps in the same way.
- The improvement observations hold what a headless run would record of the same events, from every part of the run the flow host drove, however many calls, stops and sessions it took. What went wrong in the documentation phase and in the interactive tests still reaches them. Nothing is recorded twice.
- The steps that are best-effort in a headless run are best-effort here: a failure of one ends neither the run nor the steps after it, and the user is told about it.
- Whatever a headless run would park on is asked in the terminal: a completion check that fails, a step that failed outright, a ledger commit or a push that failed or was held, and an end-of-run check that cannot be run, still fails after its fix, or whose fix could not be committed. The user's answer continues the run in the same session, with the effect it has in a headless run.
- At the end the user is shown the run's summary and the optional next step, and is told when the summary could not be written or committed.
- A run that was interrupted at any of these steps, the end-of-run checks included, started again, goes on from there. It repeats no committed step, passes over no step whose work was not committed, and commits nothing an interrupted step left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A finished run that is started again repeats no committed step and says that it is finished.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the files these steps write and in the files an end-of-run fix changes as in any other file. The documentation lists the cases in which the run cannot tell the two apart. An edit of the task prompt is still screened first and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests and their fixes and the user-review fix flow still find everything they do themselves, that flow's own closing steps included, and so do the supervised and semi-autonomous flows.
- A task run up to the end of its documentation phase, a docs catalog run typed in a terminal, the other typed flows and every headless run behave as today.
- The documentation says how the closing steps and the end-of-run checks of a task run typed in a terminal run, and that the interactive tests are the one part that still follows the session's instructions.
