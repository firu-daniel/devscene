### Task 12 — Keep the round suites that hand off at `R5d` on their subject

**Goal:** Four suites drive a round whose `R5d` is open and expect the drive to end there with `next: R5d`. Their planted configuration has `phases.docs` off, so the round's docs row now runs its check, finds the phase off and hands off at `R5d`. Make each suite say so and hold what it is about.

**Depends on:** Task 11, which puts the docs row, flow `user_review_docs_survey`, narration `[rounddocs-drive] `, after the round's Run gates row. With `R5d` open and `phases.docs` off that row dispatches no agent, commits nothing, logs `D: no docs survey: phases.docs is off; the docs entry stays open` and hands off at `R5d`.

### Targets

- `devscene-flow-host/tests/test_user_review_run_gates_drive.py`
- `devscene-flow-host/tests/test_user_review_run_gates_interruptions.py`
- `devscene-flow-host/tests/test_user_review_statistics_drive.py`
- `devscene-flow-host/tests/test_user_review_end_of_run_drive.py`

**Work:**

- [ ] Each header: the hand-off at `R5d` is the docs row's, because the planted configuration has the docs phase off while the entry is open. In `test_user_review_statistics_drive.py`, *"The engine session's own tick of `R5d`"* stays the thing planted as a commit.
- [ ] Any case whose signal used to land after the drive's last row now meets one more row, whose check is one more stopping point. Restate its expected answer from the rules, or raise the signal where the case's subject needs it, so the case still shows what its name says. A pause, a STOP, a kill or a deadline case that already stops inside the gates row needs no change.
- [ ] In `test_user_review_statistics_drive.py`, the case that starts with `R5d` open also asserts the row's one log line above and that no `docs-writer` session was started.
- [ ] Change no planted configuration, no agent script and no expected commit.

**Verification:**

- The four suites pass.
- `git diff` shows changed expectations only in cases whose drive reaches the docs row.
