# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

- **`task_4_plan.md` — say that `test_terminal_review_round.py` fails between Task 4 and Task 5.** The `session` fixture of that suite asserts `not planted.checked.exists()` ("the command ran an end-of-run check"), and its main checkout configures the check `planted`. Once Task 4 lands, every case there that reaches a round's end fails until Task 5 rewrites the fixture. Task 4 only says "What the calls print is Task 5's". It should name the suite and say that Task 5, the next task, brings it back, so that its implementer neither edits the suite nor takes the change for wrong. The finished plan repairs the suite, so nothing wrong is built.
- **`task_2_plan.md` — name one more record that cannot be told apart.** `left_by_an_older_run` compares the ledger at the recorded commit with `HEAD`'s. A docs catalog run on the same branch keeps no ledger, so a fix of its checks cut short after a round has ended leaves a record whose commit holds that round's own ledger with `R5` resolved. When the finished round is typed again, that record counts as the round's own, and an edit made in between is committed as the fix's. The task's docstring bullet lists only an undecodable record and one whose commit is gone. Add this case there, and to the list in `docs/cli.md` that Task 15 writes.

## Nice to Have

- **`task_7_plan.md` / `task_15_plan.md`** — Task 7 tells its implementer to report in the return when STOP, PAUSE or the kill switch does not stop such a round, "because Task 15 documents it". Task 15's implementer never sees that return. Its own verification bullet already points it at the suite, so the suite's docstring is the better place for that note.
