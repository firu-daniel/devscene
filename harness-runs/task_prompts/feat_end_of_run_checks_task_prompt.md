## Goal

Add an end-of-run step to the task flow that runs the checks a repository configures and, for each check that fails, applies that check's configured fix, so that a run never leaves a failing check on its branch.

Today a repository can list end-of-run checks and their fixes in its configuration, but no run applies them. Files a run writes after its Run gates phase are not checked at all.

## Decided

- The step runs after every other step of the run that writes a file on the branch, the run summary included.
- The harness ships the step with no check configured. This repository configures the machine-paths check.
- A check runs over the whole tree, not only the files the branch changed. A failing check is fixed whatever caused it, as a failing Run gates test is.
- A fix is deterministic and dispatches no agent.
- 2026-12-19: the step runs outside the sandbox, so it takes the checks, their fixes and the scripts they run from the main checkout only, never from the run's own working copy, which the run can edit.
- A finding is fixed, or the run parks. It is never only reported: not in the run summary, not in the Done section, not anywhere else.
- 2026-12-20: the run driver runs the step. A run that an engine session finishes does not get it, because the engine session is removed from headless runs later.

## Not this branch's work

- The checks at the end of a user-review fix run or a docs catalog run.
- The run analytics files, which the watcher commits after the run has ended. They already hold no home-directory path.

## Done when

- With the machine-paths check configured, a run whose branch carries a home-directory path in a tracked file ends with that path rewritten and committed, and the check passes.
- A home-directory path in a file the run commits after Run gates is fixed the same way. That includes the run summary and the records the driver commits as its drive ends.
- A check that still fails after its fix parks the run with a question naming the check.
- A check or a fix that cannot be run parks the run the same way.
- Once that question is answered, the check runs again, and the run finishes only when it passes.
- A parked run is not reported as completed.
- With several checks configured, each one passes over the tree the run ends with.
- A check that passes changes no file and adds no commit.
- A run stopped between a fix and its commit ends, once resumed, with the fix committed once.
- A check, a fix or a script they run, changed in the run's working copy, has no effect on what the step runs.
- A repository with no check configured runs exactly as it does today.
- The setting's documentation says when a run applies the checks.
