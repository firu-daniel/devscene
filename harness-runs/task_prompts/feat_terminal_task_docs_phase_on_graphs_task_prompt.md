## Goal

Make the documentation phase of a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graph as a headless run, so that from the passed gates until the phase ends its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a run until its gates have passed. The session then follows long instruction documents through the documentation phase and the closing steps. For the documentation phase it works out what to survey, keeps the target list, builds the prompts of the documents' writer and reviewer, reads their returns, makes the commits and ticks the ledger itself. A headless run does the same work from a graph and the flow host's code. Every change to the phase has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-26: `feat_terminal_task_run_gates_on_graphs` and the three `feat_terminal_task_…_on_graphs` branches before it built this for a task run up to its passed gates, and `feat_terminal_docs_run_on_graphs` built it for a docs catalog run. The documentation phase works the same way for the user, and reuses them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a task run typed in a terminal, and everything after the documentation phase: the branch statistics, the improvement observations, the clarification digest and the end of the run. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- The user-review fix flow typed in a terminal, its documentation phase included.
- Any change to what a headless run does.

## Done when

- A task run typed in a terminal takes its whole documentation phase from the graph a headless one walks: the decision whether a survey is needed, the survey, the target list, every document with its review and revisions, the documentation index, and the ledger entry of the phase.
- For the same branch and the same agent answers, both ways of running it send the agents the same prompts and leave the same target list, documents, reviews, registers, ticks, ledger entries and commits.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the gates and the documentation phase, or between that phase and the step after it. With the phase turned off for the run, the run goes from the gates to that step as today.
- The phase stays best-effort: a failed survey, a skipped document or a refused commit ends neither the run nor the phase where it does not end a headless one's, and the user is told about it.
- Whatever a headless run would park on is asked in the terminal: the phase found turned off in the middle of the run, a step that failed outright, and a ledger commit or a push that failed or was held. The user's answer continues the run in the same session, with the effect it has in a headless run.
- A run that was interrupted at any step of the phase, started again, goes on from there. It makes no committed survey and no committed document again, and commits nothing an interrupted agent left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A run whose documentation phase is over goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the documents, the target list, the registers and the review folders as in any other file. The documentation lists the cases in which the run cannot tell the two apart. An edit of the task prompt is still screened first and then treated as today.
- The session still writes the improvement observations at their own step, and what went wrong in the documentation phase still reaches them.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the closing steps and the user-review fix flow still find everything they do themselves, that flow's own documentation phase included, and so do the supervised and semi-autonomous flows.
- A task run up to its passed gates, a docs catalog run typed in a terminal, the other typed flows and every headless run behave as today.
- The documentation says how the documentation phase of a task run typed in a terminal runs, and which parts of the run still follow the session's instructions.
