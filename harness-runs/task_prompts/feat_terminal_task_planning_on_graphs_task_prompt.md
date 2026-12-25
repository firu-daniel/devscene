## Goal

Make the start and the planning of a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graphs as a headless run, so that until the plan is committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today that session follows long instruction documents: it writes the ledger, screens the task prompt, builds every agent's prompt, and makes the commits itself. A headless run does the same work from two graphs and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present, and it runs the interactive tests, which a headless run skips.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions, and semi-autonomous planning keeps walking its graph and making its own commits as it does today.
- 2026-12-25: `feat_terminal_docs_run_on_graphs` built this for a docs catalog run. A task run works the same way for the user, and reuses it.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- Implementation and everything after it in a task run typed in a terminal. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- The user-review fix flow typed in a terminal.
- Any change to what a headless run does.

## Done when

- A task run typed in a terminal takes every step up to the committed plan from the graphs a headless one walks: the ledger, the prompt-injection screen, the task plan with its review rounds, and the UI-test plan.
- For the same task prompt and the same agent answers, both ways of running it send the agents the same prompts and leave the same plans, review files, ledger entries, records and commits. Two differences stay: a typed run leaves the interactive-test entry open where the QA phase is on, and it writes its improvement observations at its end, as today.
- The reviewers of one plan round run at the same time, as sub-agents of the session the user typed the command in. No other agent session is started.
- Whatever a headless run would park on is asked in the terminal, a plan writer's questions included, and the user's answer continues the run in the same session. A file the screen finds unsafe still ends the run, with no way past it.
- Once the plan is committed, the same session goes on with implementation without the user typing anything, and finds what it needs there, on a fresh run and on a resumed one.
- A run that was interrupted at any step up to there, started again, goes on from there: it repeats no committed round or plan, and a round in which only some reviewers had answered is completed correctly. This also holds when a headless run did the first part, and when a headless run takes over from a session.
- A run whose planning is already finished goes straight on with its first open step.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they do today, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, apart from an edit of the task prompt, which is screened first and then treated as today.
- When the flow host's environment is missing, the command stops before any agent starts and names the command that builds it.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. What semi-autonomous planning reads still tells it everything it does itself.
- A docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how a task run typed in a terminal runs, and which part of it still follows the session's instructions.
