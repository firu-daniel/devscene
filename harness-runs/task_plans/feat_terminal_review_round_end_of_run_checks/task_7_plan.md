### Task 7 — Prove interruptions, stops and changes of route at a round's checks

**Goal:** A round cut before or during its checks finishes them when it is started again, on either route: a fix cut short is committed once, no closing step is done again, and a question left open is asked again.

**Depends on:**

- Task 4: a typed round runs the checks in its last call and stays at work until they have passed.
- Task 6: `RoundPlanningRun(…, checks=[PlantedCheck(name, check, fix)])` configures them, and its wrapper takes the commit kind `end-of-run-fixes`, which can be refused, killed and have its push held.

**What is there.** `tests/test_terminal_closing_interruptions.py` proves a kill between a fix and its commit for a task run, with a script that kills its parent once (`_DIES_ONCE`), in three orders of route. The step's code is the same for a round. What a round adds is its start: whether the setup row, the graph gate and the record of owed checks let the next drive reach the step at all. Prove that, and not the step again.

### Targets

- `devscene-flow-host/tests/test_terminal_review_checks_interruptions.py` (new)

**Work:**

- [ ] A round killed between a fix and its commit, in three orders: a session taken up by a session, a session by a headless run, a headless run by a session. Each ends with one commit of the fixes, with no closing step's commit made again and no question asked.
- [ ] A session killed after the commit of `R5` and before the first check: the next command runs the checks, writes no file again, and does not say that the round was already finished.
- [ ] A question of the checks left open by a headless run is asked by a session, and its answer ends the round. One left open by a session and then answered is gone on from by a headless run. One left open by a session is asked again by the next command, with nothing run in between.
- [ ] STOP, PAUSE and the kill switch, each placed beside the answer to a question of the checks: the next command stops with its reason and runs no check, and once the file is gone the command goes on with the same round to its end. Take the reasons and the `go_on:` lines from `commands/terminal_run.py`. If one of the three does not stop such a round, assert what the code does and say so in the return, because Task 15 documents it.
- [ ] A finished round typed again whose check fails now: the fix is made and committed, and the last note is `the run was already finished`.

**Verification:**

- `test_terminal_review_checks_interruptions.py` passes. Its docstring names, for each combination left out, the case that proves it.
- No case asserts a duration.
- A combination of kill point, route and file beyond those listed is added only when it fails for a reason none of these does.
