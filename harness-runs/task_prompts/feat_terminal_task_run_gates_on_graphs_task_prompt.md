## Goal

Make the Run gates phase of a task run typed in a terminal, `/devscene:branch-start-plan-autonomous`, walk the same graph as a headless run, so that from the end of the interactive tests until the gates pass its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a run until the fixes of its last review are committed. The session then follows long instruction documents through the interactive tests, the gates and the closing steps. For the gates it works out the round, starts the gates and waits for them, builds the prompts of the test fix plan's writer and reviewer, reads their returns, runs the fixes, makes the commits and ticks the ledger itself. A headless run does the same work from a graph and the flow host's code. Every change to the phase has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present, so its gates run without one too. It also runs the interactive tests, which a headless run skips.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-25: `feat_terminal_task_planning_on_graphs`, `feat_terminal_task_implementation_on_graphs` and `feat_terminal_task_reviews_on_graphs` built this for a task run up to its last review's fixes. The gates work the same way for the user, and reuse it.
- 2026-12-26: this branch also closes a gap in headless runs. `feat_terminal_task_reviews_on_graphs` made a headless run take back a tick that no commit holds for tasks and for the findings of the reviews, but not for the fixes of a gate round. Such a run, killed between the tick of a test fix and its commit and then continued headless, takes the fix for done although its work is lost.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a task run typed in a terminal, and everything after the gates: the documentation phase and the closing steps. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- The user-review fix flow typed in a terminal, its gates included.
- Any other change to what a headless run does.

## Done when

- A task run typed in a terminal takes every gate round, every test fix plan with its review, and every test fix from the graph a headless one walks, up to the ledger entry that says the gates passed.
- For the same branch, the same gate results and the same agent answers, both ways of running it send the agents the same prompts and leave the same plans, reviews, files, ticks, ledger entries, records and commits.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The gates do not start while the interactive tests are still open in the ledger. The user types nothing between the last review and the interactive tests, between those and the gates, or between the gates and the step after them. This holds when the interactive tests ran, when they are turned off, and when the branch has none to run.
- A gate round is started once and its result is collected however long the round takes, also when it lasts longer than one command of a session may run. A round that was running or had finished when the session ended is taken up when the command is typed again, under the same rules as in a headless run.
- Whatever a headless run would park on is asked in the terminal: a question or a blocker of an agent, a test fix plan with nothing to fix on this branch or whose review does not pass within the limit, the limit of gate rounds, gates that could not be started or gave no result, a change to a workflow file that the user has to make by hand, and a commit or push that failed or was held. The user's answer continues the run in the same session, and it reaches the round or the fix it is about and no other.
- A run that was interrupted at any step of the gates, started again, goes on from there. It repeats no committed plan and no committed fix, does an interrupted one again as a whole, and commits nothing an interrupted agent left behind as another step's work. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A headless task run that was killed between the tick of a test fix and the commit that should hold it does that fix again when it is continued.
- A run whose gates have passed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they stop a headless one, also while a gate round is running, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in any file of the repository, is neither discarded nor committed, and the exceptions the documentation already names for tasks and review fixes hold for test fixes too. The documentation says what a gate result covers while the user has uncommitted changes. An edit of the task prompt is still screened first and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the documentation phase and the closing steps, the supervised and semi-autonomous flows and the user-review fix flow still find everything they do themselves, the gates of those other flows included.
- A task run's start, planning, implementation and reviews, a docs catalog run typed in a terminal, the other typed flows, and, apart from the gap named above, every headless run behave as today.
- The documentation says how the gates of a task run typed in a terminal run, and which parts of the run still follow the session's instructions.
