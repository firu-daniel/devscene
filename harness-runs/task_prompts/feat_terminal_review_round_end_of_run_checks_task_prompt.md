## Goal

Make a user-review round typed in a terminal, `/devscene:branch-start-user-review-fix-autonomous`, finish with the configured end-of-run checks and their fixes, as a headless round and a task run typed in a terminal do.

Today such a round is over once its section of the run summary is committed. The project's `endOfRunChecks` are not run, so what they would have found and fixed stays on the branch, and the user learns of it later or not at all. It is the only fully autonomous flow without them.

## Decided

- 2026-11-23: a flow typed in a terminal walks its graphs through `flow-walker.sh`.
- 2026-12-01: the flow keeps its session. The steps that need no agent run through the same flow host code as in a headless run.
- 2026-12-19: this holds for the fully autonomous flows only. The supervised and semi-autonomous flows keep their session's instructions.
- 2026-12-28: `feat_terminal_task_closing_steps_on_graphs` gave a task run typed in a terminal these checks, and `feat_terminal_review_round_end_on_graphs` brought a typed round to its end without them. The checks of a round work for the user as those of a task run do.
- 2026-12-28: a newer review file waits until the older round's checks have passed, not only until its summary is committed.
- 2026-12-28: no duplicate proof in this branch's tests. The test time of the flow host is now mostly cases that repeat a run for many combinations of stop point, mode and file. Add a combination only when it proves something no other case does, the existing cases of a task run, of a docs catalog run and of the earlier parts of a round included. This is not a limit on the number of tests: every distinct behaviour still gets its case.
- This work is unreleased. No fallback or setting keeps a typed round without the checks.

## Not this branch's work

- The interactive tests of a round typed in a terminal, with their fixes. The session goes on running those from its instructions.
- Any change to what the checks do, to how they are configured, or to what a headless run does.

## Done when

- A round typed in a terminal goes from its last closing step to the configured checks by itself. The user types nothing in between, and the round is over only when every check passes or none is configured.
- With no check configured, a round ends as it does today.
- For the same branch, the same checks and the same answers, a typed and a headless round leave the same fixes, commits and questions. The tests state each difference that comes from the user working in the same checkout.
- No agent session is started for the checks.
- Every question a headless round's checks park on is asked in the terminal, and so is a push held before or after the fixes. The answer goes on with the same round in the same session, and any answer runs the checks again.
- A first fix is not started over an uncommitted change of the user's: the round names the check and the files, and asks. A change of the user's is never committed with a fix, in a run copy and in the main checkout. The documentation lists the cases in which the run cannot tell the two apart.
- What the round itself left uncommitted, such as a closing file whose commit was refused, does not hold up a fix, unless the user has changed it since.
- A round interrupted before or during the checks, started again, finishes them: a fix cut short is committed once, and no closing step is done again. This also holds with a question open or answered, when a headless run did the first part, and when a headless run takes over from a session.
- A newer review file that arrives before the checks have passed waits until they have, also when a question is answered, when the call was cut off, or when the command is typed again. The user is then shown the section of the round that ended and told which file waits, and typing the command after that starts the newer round. The documentation says so, and says what a user can do who does not want to wait.
- A finished round that is typed again, with no newer review file, applies the checks once more, as a finished task run does, and says that it was already finished.
- At the end the user is shown what they are shown today. They also learn what the checks fixed, and what of the fixes could not be pushed.
- The documentation says when STOP, PAUSE and the kill switch still stop a round that has reached its checks.
- Nothing in the repository's code, scripts, plugin files or documentation still says that a round typed in a terminal gets no end-of-run checks. Dated decision records keep their text, and a new entry says what it replaces.
- A round up to its last closing step, a task run and a docs catalog run typed in a terminal, the other typed flows, and every headless run behave as today.
