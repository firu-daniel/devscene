## Goal

Make the reviews of the implemented branch in a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graphs as a headless run, so that until the last review's fixes are committed its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a run until every task is committed. From there the session follows long instruction documents through the business-parity, architecture, code and skeptic reviews: it builds each reviewer's prompt, reads the return, has a review checked, puts a reviewer's questions to the user, runs the fixes, makes the commits and ticks the ledger itself. A headless run does the same work from graphs and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-08: every question a reviewer returns stops the run until the user has answered it, with no grading.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present, and it runs the interactive tests, which a headless run skips.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-25: `feat_terminal_task_planning_on_graphs` built this for a task run's start and planning, and `feat_terminal_task_implementation_on_graphs` for its implementation. The reviews work the same way for the user, and reuse it.
- 2026-12-25: this branch also closes a gap in headless runs that the implementation branch found and left. A headless run killed between a tick and the commit that should hold it, then continued headless, takes the tick for done, so that task is passed over and its work is lost.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- Everything after the last review's fixes in a task run typed in a terminal: the interactive tests, the gates, the documentation phase and the closing steps. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- The user-review fix flow typed in a terminal.
- Any other change to what a headless run does.

## Done when

- A task run typed in a terminal takes every review of the implemented branch, and every fix a review asks for, from the graphs a headless one walks, up to the ledger entry that says the skeptic review's findings are fixed. A review the configuration turns off is skipped as in a headless run.
- For the same branch and the same agent answers, both ways of running it send the reviewers and the implementers the same prompts and leave the same reviews, files, ticks, ledger entries, records and commits.
- Every reviewer and implementer is a sub-agent of the session the user typed the command in. No other agent session is started.
- The user types nothing between the last task and the first review, between two reviews, or between the last review and the step after it. The session finds what it needs for the rest of the run, what the reviewers reported included, on a fresh run and on a resumed one.
- Whatever a headless run would park on is asked in the terminal: a reviewer's questions, a blocker, a review that does not pass its check within the limit, a change to a workflow file that the user has to make by hand, and a commit or push that failed or was held. The user's answer continues the run in the same session, and it reaches the review or the finding it is about and no other.
- A run that was interrupted at any step of the reviews, started again, goes on from there. It repeats no committed review and no committed fix, does an interrupted one again as a whole, and commits nothing an interrupted agent left behind as another step's work. This also holds with a reviewer's question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A headless run that was killed between the tick of a task or of a review's finding and the commit that should hold it does that task or finding again when it is continued.
- A run whose reviews are all finished goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they do today, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in any file of the repository, a review's own files included, is neither discarded nor committed. An edit made while an agent is at work may count as the run's, and the documentation names every other case in which the run cannot tell the two apart. An edit of the task prompt is still screened first and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own. The interactive tests' and the gates' fixes, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves.
- A task run's start, planning and implementation, a docs catalog run typed in a terminal, the other typed flows, and, apart from the gap named above, every headless run behave as today.
- The documentation says how the reviews of a task run typed in a terminal run, and which part of the run still follows the session's instructions.
