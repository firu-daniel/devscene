## Goal

Make the start and the fix planning of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graphs as a headless round, so that until the fix plan is committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today that session follows long instruction documents: it writes the round's ledger, screens the input files, builds every agent's prompt, and makes the commits itself. A headless round does the same work from two graphs and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-26: the `feat_terminal_task_…_on_graphs` branches built this for a whole task run, and `feat_terminal_docs_run_on_graphs` for a docs catalog run. A user-review round works the same way for the user, and reuses them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The fixes and everything after them in a round typed in a terminal. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes every step up to the committed fix plan from the graphs a headless one walks: the check for a review file, the round's ledger, the prompt-injection screen, the working tree check, and the fix plan with its review rounds.
- For the same review file and the same agent answers, both ways of running it send the agents the same prompts and leave the same fix plan, review files, lessons, ledger entries, records and commits. Two differences stay: a typed round leaves the interactive-test entry open where the QA phase is on, and it writes its improvement observations at its end, as today. The tests state any other difference.
- The reviewers of one plan round run at the same time, as sub-agents of the session the user typed the command in. No other agent session is started.
- Whatever a headless round would park on is asked in the terminal, a plan writer's questions, a missing review file and uncommitted changes found at the start included, and the user's answer continues the round in the same session, with the effect it has in a headless round. A file the screen finds unsafe still ends the run, with no way past it.
- Once the fix plan is committed, the same session goes on with the fixes without the user typing anything, and finds what it needs there, on a fresh round and on a resumed one. This also holds for a round with nothing to fix.
- What went wrong up to there still reaches the round's improvement observations, and nothing is recorded twice.
- A new round starts correctly over the finished ledger of a task run or of an earlier round, whichever way that one ran.
- A round that was interrupted at any step up to there, started again, goes on from there: it repeats no committed round or plan, and a plan round in which only some reviewers had answered is completed correctly. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose fix planning is already finished goes straight on with its first open step.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, in the files these steps write, the lessons ledger included, as in any other file. The exceptions are the files the screen covers: an edit of a review file or of the task prompt is screened before an agent works from it, and then treated as today. The documentation lists the cases in which the run cannot tell the user's change from its own.
- When the flow host's environment is missing, the command stops before any agent starts and names the command that builds it.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The fixes and everything after them still find everything they do themselves, and so do the supervised and semi-autonomous user-review flows.
- A task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how a user-review round typed in a terminal runs, and which part of it still follows the session's instructions.
