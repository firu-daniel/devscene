## Goal

Make the UI-test plan update of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graph as in a headless round, so that until the updated plan is committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a round until its last fix is committed. From there the session follows instruction documents: it starts the agent that updates the branch's UI-test plan for the round's fixes, reads its return, commits the plan and ticks the ledger itself. A headless round does the same work from a graph and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-27: `feat_terminal_review_round_planning_on_graphs` and `feat_terminal_review_round_fixes_on_graphs` built this for a round's start, fix planning and fixes. The UI-test plan update works the same way for the user, and reuses them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests, and everything after them in a round typed in a terminal. The session goes on with those from its instructions, as today, their fixes included, until later branches move them. The end-of-run checks come with the last of those branches.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes the UI-test plan update from the graph a headless one walks, up to the ledger entry that says it is done. This holds for a branch that has a UI-test plan, one that has none yet, one whose fixes need no change to it, and one that renders no UI.
- For the same fixes and the same agent answers, both ways of running it send the agent the same prompts and leave the same plan files, ticks, ledger entries, records and commits. The tests state any difference.
- The agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the last fix and the update, or between the update and the next step. The session then runs the interactive tests where they are still open, and otherwise goes on with the next open step. It finds what it needs for the rest of the round, on a fresh round and on a resumed one.
- A round in a project with the interactive-test phase off updates no plan and goes on as today. A round whose interactive tests a headless run marked skipped still has its plan updated, and they stay skipped.
- Whatever a headless round would park on is asked in the terminal: the agent's questions, its blocker, an update that has to be made again too often, and a commit or push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round.
- What went wrong in the update still reaches the round's improvement observations, with what went wrong in the planning and the fixes, and nothing is recorded twice.
- A round that was interrupted at any step of the update, started again, goes on from there. It repeats no committed update and commits nothing an interrupted agent left behind. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose update is committed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted, a half-finished set of interactive tests included.
- A newer review file that arrives during the update does not mix the two rounds: the update is made for the fixes of the round at work.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in the UI-test plan or in any other file of the repository, is neither discarded nor committed. An edit made while the agent is at work may count as the run's, and the documentation names every other case in which the run cannot tell the two apart. An edit of a review file or of the task prompt is still screened before an agent works from it, and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. Everything after the update still finds what it does itself, the round's closing summary included, and so do the supervised and semi-autonomous user-review flows.
- A round's start, fix planning and fixes, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the UI-test plan update of a user-review round typed in a terminal runs, and which part of the round still follows the session's instructions.
