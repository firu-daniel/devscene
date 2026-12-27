## Goal

Make the Run gates phase of a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, walk the same graph as in a headless round, so that from the end of the interactive tests until the gates pass its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today the flow host drives such a round until its UI-test plan is updated. The session then follows instruction documents through the interactive tests, the gates and the closing steps. For the gates it works out the gate round, starts the gates and waits for them, has the test fix plan written and reviewed, runs the test fixes and their reviews, makes the commits and ticks the ledger itself. A headless round does the same work from a graph and the flow host's code. Every change to the phase has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present, so its gates run without one too. It also runs the interactive tests, which a headless run skips.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-27: `feat_terminal_task_run_gates_on_graphs` built this for the gates of a task run, and `feat_terminal_review_round_planning_on_graphs`, `feat_terminal_review_round_fixes_on_graphs` and `feat_terminal_review_round_ui_test_plan_on_graphs` built it for a round up to its updated UI-test plan. A round's gates work the same way for the user, and reuse them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The interactive tests of a round typed in a terminal, their fixes included, and everything after the gates: the documentation phase and the closing steps. The session goes on with those from its instructions, as today, until later branches move them. The end-of-run checks come with the last of those branches.
- Any change to what a headless run does.

## Done when

- A round typed in a terminal takes every gate round, every test fix plan with its review, and every test fix with its reviews from the graph a headless one walks, up to the ledger entry that says the gates passed.
- For the same branch, the same gate results and the same agent answers, both ways of running it send the agents the same prompts and leave the same plans, reviews, files, ticks, ledger entries, records and commits. The tests state any difference.
- Every agent is a sub-agent of the session the user typed the command in. No other agent session is started.
- The gates do not start while the interactive tests are still open in the ledger. The user types nothing between the UI-test plan update and the interactive tests, between those and the gates, or between the gates and the step after them. This holds when the interactive tests ran, when they are turned off, when a headless run marked them skipped, and when the branch has none to run. The session finds what it needs for the rest of the round, on a fresh round and on a resumed one.
- A gate round is started once and its result is collected however long the round takes, also when it lasts longer than one command of a session may run. A gate round that was running or had finished when the session ended is taken up when the command is typed again, under the same rules as in a headless run.
- The gate rounds, plans, fixes, questions and answers of the task run and of earlier user-review rounds on the branch are never taken for this round's.
- Whatever a headless round would park on is asked in the terminal: a question or a blocker of an agent, a test fix plan with nothing to fix on this branch or whose review does not pass within the limit, a test fix whose reviews keep failing, the limit of gate rounds, gates that could not be started or gave no result, a change to a workflow file that the user has to make by hand, and a commit or push that failed or was held. The user's answer continues the round in the same session, with the effect it has in a headless round, and it reaches the gate round or the fix it is about and no other.
- What went wrong in the gates still reaches the round's improvement observations, with what went wrong in the planning, the fixes, the UI-test plan update and the interactive tests, and nothing is recorded twice.
- A round that was interrupted at any step of the gates, started again, goes on from there. It repeats no committed plan and no committed fix, does an interrupted one again as a whole, and commits nothing an interrupted agent left behind as another step's work. The failed reviews a test fix already has still count. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A round whose gates have passed goes straight on with its first open step, and changes nothing an interrupted later step left uncommitted.
- A newer review file that arrives during the interactive tests or the gates does not mix the two rounds: the gates are run, and their failures fixed, for the round at work, also when the flow host is started again after the interactive tests or after an answered question.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the round as they stop a headless one, also while a gate round is running, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make, in any file of the repository, is neither discarded nor committed by a step of the gates. An edit made while an agent is at work may count as the run's, and the documentation names every other case in which the run cannot tell the two apart. It also says what a gate result covers while the user has uncommitted changes. An edit of a review file or of the task prompt is still screened before an agent works from it, and then treated as today.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graph owns. The interactive tests and their fixes, the documentation phase and the closing steps, the round's closing summary included, still find what they do themselves, and so do the supervised and semi-autonomous flows, their gates included.
- A round's start, fix planning, fixes and UI-test plan update, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
- The documentation says how the gates of a user-review round typed in a terminal run, and which parts of the round still follow the session's instructions.
