### Task 24 — Document the typed tests in the flow host's README

**Goal:** `devscene-flow-host/README.md` says how the flow host runs a typed task run's interactive tests, what it keeps, and what it cannot tell apart.

**Depends on:** Tasks 3 to 16, whose modules it describes: `records/ui_test_rounds.py`, `host/test_results.py`, `host/dev_server_record.py`, `host/dev_server.py`, `host/test_findings.py`, `host/test_dispatch.py`, `host/test_observations.py`, `host/test_round_functions.py`, `host/test_round_parks.py`, `host/interactive_tests_run.py`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it reads, answers and keeps`: the new modules in the lists of `records` and `host`, and the twelve rows of the task engine become thirteen.
- [ ] **A task run typed in a terminal**: replace **The one hand-over** and **The interactive tests**. The flow host runs the tests between the reviews and the gates. The one hand-over is at `E` after a failed round, with `findings:` naming the list; the session fixes it and issues `run` again.
- [ ] The dev server: the one command of the run copy the flow host runs besides the gate script, and why; how a process is known as the run's; when it is stopped; that a table that cannot be read stops nothing and is told to the user.
- [ ] The records beside the walk, `test_results/` and `dev_servers/`, and what cannot be told apart: a user's file in the round's folder under a name of the test that goes out, one where the merged index is written, and an edit of a tester's file while that tester is out.
- [ ] `## The command line`: the `findings:` line and the new wait. Sweep the file for other sentences that call a task run's interactive tests the session's, with `grep -n -i "interactive test" devscene-flow-host/README.md`. The passages on a user-review round stay.

**Verification:**

- Every module, function and file name in the new text exists.
- No sentence says that a task run's session starts a server, picks a test, commits a pass or ticks `E`.
