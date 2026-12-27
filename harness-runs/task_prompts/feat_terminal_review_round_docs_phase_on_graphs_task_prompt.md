## Goal

Make the documentation phase of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graph as in a headless round, so that from the passed gates until the phase ends its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a round until its gates have passed, apart from the interactive tests. The session then follows instruction documents through the documentation phase and the closing steps. For the documentation phase it works out what to survey since the branch's last survey, keeps the target list, builds the prompts of the documents' writer and reviewer, reads their returns, makes the commits and ticks the ledger itself. A headless round does the same work from a graph and the flow host's code. Every change to the phase has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-27: `feat_terminal_task_docs_phase_on_graphs` built this for the documentation phase of a task run, and the four `feat_terminal_review_round_…_on_graphs` branches built it for a round up to its passed gates. A round's documentation phase works the same way for the user, and reuses them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a round typed in a terminal, and everything after the documentation phase: the branch statistics, the improvement observations, the clarification digest and the end of the round. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes its whole documentation phase from the graph a headless one walks: the decision whether a survey is needed, the survey, the target list with the entries an earlier survey left open, every document with its review and revisions, the documentation index, and the ledger entry of the phase.
- For the same branch and the same agent answers, both ways of running it send the agents the same prompts and leave the same target list, documents, reviews, registers, ticks, ledger entries and commits. This holds for the first round after a task run that documented the branch, after one that did not, and for a later round. The tests state any difference.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the gates and the documentation phase, or between that phase and the step after it. With the phase turned off for the round, the round goes from the gates to that step as today. The session finds what it needs for the rest of the round, on a fresh round and on a resumed one.
- The phase stays best-effort: a failed survey, a skipped document or a refused commit ends neither the round nor the phase where it does not end a headless one's, and the user is told about it.
- Whatever a headless round would park on is asked in the terminal: the phase found turned off in the middle of the round, a step that failed outright, and a ledger commit or a push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round.
- The sections, questions and answers that the task run and earlier rounds left on the branch are never taken for this round's.
- A round that was interrupted at any step of the phase, started again, goes on from there. It makes no committed survey and no committed document again, and commits nothing an interrupted agent left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose documentation phase is over goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- A newer review file that arrives during the phase does not mix the two rounds, also when a question is answered or the command is typed again, and no document the older round still had to write is lost. The documentation says which round goes on in each case.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the documents, the target list, the registers and the review folders as in any other file, also at the end of the phase and when the phase is turned off. The documentation lists the cases in which the run cannot tell the two apart. An edit of a review file or of the task prompt is still screened before an agent works from it, and then treated as today.
- What went wrong in the documentation phase still reaches the round's improvement observations, with what went wrong in the earlier parts, and nothing is recorded twice.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes and the closing steps, the round's closing summary included, still find everything they do themselves, and so do the supervised and semi-autonomous flows.
- A round's start, fix planning, fixes, UI-test plan update and gates, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the documentation phase of a user-review round typed in a terminal runs, and which parts of the round still follow the session's instructions.
