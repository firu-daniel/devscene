## Goal

Make a docs catalog run typed in a terminal, `/devscene:branch-start-docs-autonomous`, walk the same graphs as a headless one, so that its session only starts the agents it is told to start, passes on what they return, and talks to the user.

Today that session follows a long instruction document: it parses the checklist, writes the prompts, ticks the boxes and makes the commits itself. A headless run does the same work from two graphs and the flow host's code. Every change to the flow has to be made twice, and the two can come apart.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run, and each agent gets the prompt the flow host builds.
- 2026-12-09: a session typed in a terminal has no sandbox, because the user is present.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions, and semi-autonomous planning keeps walking its graph as it does today.
- 2026-12-21: a claim the writer cannot check stays marked `⚠️ unverified`. A docs catalog run never stops to ask about one.
- 2026-12-25: a docs catalog run typed in a terminal also ends with the configured end-of-run checks. Until now only runs the driver finishes got them.
- This work is unreleased. No fallback or setting keeps the old way of running it.

## Not this branch's work

- The task flow and the user-review fix flow typed in a terminal. Later branches move them, and they reuse what this branch builds, including for steps that start several agents at once.
- Any change to what a headless run does.

## Done when

- A docs catalog run typed in a terminal takes every step from the graphs a headless one walks: the start with its prompt-injection screen, each document with its review and revisions, the `INDEX`, the run's section of the run summary, then the end-of-run checks.
- For the same checklist and the same agent answers, both ways of running it send the agents the same prompts and leave the same documents, ticks, records and commits.
- The agents run as sub-agents of the session the user typed the command in. No other agent session is started.
- Whatever a headless run would park on is asked in the terminal, and the user's answer continues the run in the same session. A file the screen finds unsafe still ends the run, with no way past it.
- A run that was interrupted at any step, started again, goes on from there: it repeats no committed document, and no box stays ticked without its document in a commit. This also holds when a headless run did the first part, and when a headless run takes over from a session.
- STOP, the global kill switch, PAUSE and the self-pause when the API is overloaded stop the run as they do today, and the user is told how to go on.
- The command works in a run copy and in the main checkout. A change of the user's that the run did not make is neither discarded nor committed, apart from an edit of the checklist, which is screened and committed as today.
- When the flow host's environment is missing, the command stops before any agent starts and names the command that builds it.
- The flow's instructions hold what the session itself has to do and the text the prompts are built from, and no longer describe steps the graphs own.
- The other flows typed in a terminal, and every headless run, behave as today.
- The documentation says how a docs catalog run typed in a terminal runs, and that it gets the end-of-run checks.
