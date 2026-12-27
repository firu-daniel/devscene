## Goal

Make the fixes of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graph as a headless round, so that until the last fix is committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a round up to its committed fix plan. From there the session follows long instruction documents: it picks each finding, builds the prompts of its implementer and its reviewer, reads what they return, makes the commit and ticks the ledger itself. A headless round does the same work from a graph and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-27: `feat_terminal_review_round_planning_on_graphs` built this for a round's start and fix planning, and the `feat_terminal_task_…_on_graphs` branches for a whole task run. The fixes work the same way for the user, and reuse them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The UI-test plan update and everything after it in a round typed in a terminal. The session goes on with those from its instructions, as today, their fixes included, until later branches move them. The end-of-run checks come with the last of those branches.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes every fix of the plan from the graph a headless one walks, each with its implementer, its reviewer and its commit, up to the ledger entry that says all fixes are implemented.
- For the same fix plan and the same agent answers, both ways of running it send the agents the same prompts and leave the same files, review files, ticks, ledger entries, records and commits. The tests state any difference.
- Every implementer and reviewer is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the committed fix plan and the first fix, or between the last fix and the next step. The session finds what it needs for the rest of the round, on a fresh round and on a resumed one. This also holds for a round with nothing to fix.
- Whatever a headless round would park on is asked in the terminal: an agent's blocker, a fix whose review keeps failing up to the limit, a change to a workflow file that the user has to make by hand, and a commit or push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round, and an answer about one fix reaches that fix and no other.
- What went wrong in the fixes still reaches the round's improvement observations, with what went wrong in the planning, and nothing is recorded twice.
- A round that was interrupted at any step of the fixes, started again, goes on from there. It repeats no committed fix, loses no fix whose tick no commit holds, and commits nothing an interrupted agent left behind as another fix's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose fixes are all committed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in any file of the repository, is neither discarded nor committed. An edit made while an agent of a fix is at work may count as the run's, and the documentation names every other case in which the run cannot tell the two apart. An edit of a review file or of the task prompt is still screened before an agent works from it, and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. Everything after the fixes still finds what it does itself, and so do the supervised and semi-autonomous user-review flows.
- A round's start and fix planning, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the fixes of a user-review round typed in a terminal run, and which part of the round still follows the session's instructions.
