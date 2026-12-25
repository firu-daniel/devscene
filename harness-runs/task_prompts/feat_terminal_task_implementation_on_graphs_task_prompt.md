## Goal

Make the implementation of the planned tasks in a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graph as a headless run, so that until the last task is committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a run up to its committed plan. From there the session follows long instruction documents: it picks each task, builds the implementer's prompt, reads its return, makes the commit and ticks the ledger itself. A headless run does the same work from a graph and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present, and it runs the interactive tests, which a headless run skips.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-25: `feat_terminal_docs_run_on_graphs` built this for a docs catalog run and `feat_terminal_task_planning_on_graphs` for a task run's start and planning. Implementation works the same way for the user, and reuses it.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The reviews of the implemented branch and everything after them in a task run typed in a terminal. The session goes on with those from its instructions, as today, their fixes included, until later branches move them. The end-of-run checks come with the last of those branches.
- The user-review fix flow typed in a terminal.
- Any change to what a headless run does.

## Done when

- A task run typed in a terminal takes every task of the plan from the graph a headless one walks, up to the ledger entry that says all tasks are implemented.
- For the same plan and the same agent answers, both ways of running it send the implementers the same prompts and leave the same files, ticks, ledger entries and commits.
- Every implementer is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the committed plan and the first task, or between the last task and the first review. The session finds what it needs for the reviews and for the end of the run, on a fresh run and on a resumed one.
- Whatever a headless run would park on is asked in the terminal: an implementer's blocker, a change to a workflow file that the user has to make by hand, and a commit or push that failed or was held. The user's answer continues the run in the same session, and an answer about a task reaches that task and no other.
- A run that was interrupted at any step of the implementation, started again, goes on from there. It repeats no committed task, does an interrupted task again as a whole, and commits nothing an interrupted agent left behind as another task's work. This also holds when a headless run did the first part, and when a headless run takes over from a session.
- A run whose tasks are all committed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they do today, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in any file of the repository, is neither discarded nor committed. An edit made while an implementer is at work may count as the run's, and the documentation names every other case in which the run cannot tell the two apart. An edit of the task prompt is still screened first and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The reviews' fixes, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves.
- A task run's start and planning, a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the implementation of a task run typed in a terminal runs, and which part of the run still follows the session's instructions.
