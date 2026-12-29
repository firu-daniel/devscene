# Task plan review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_4_plan.md` — say that `test_terminal_review_round.py` fails between Task 4 and Task 5.** The `session` fixture of that suite asserts `not planted.checked.exists()` ("the command ran an end-of-run check"), and its main checkout configures the check `planted`. Once Task 4 lands, every case there that reaches a round's end fails until Task 5 rewrites the fixture. Task 4 only says "What the calls print is Task 5's". It should name the suite and say that Task 5, the next task, brings it back. The finished plan repairs the suite, so nothing wrong is built.
- **`task_2_plan.md` — name one more record that cannot be told apart.** `left_by_an_older_run` compares the ledger at the recorded commit with `HEAD`'s. A docs catalog run on the same branch keeps no ledger. When a fix of its checks is cut short after a round has ended, the record's commit holds that round's own ledger with `R5` resolved. If the finished round is then typed again, the record counts as the round's own, and an edit made in between is committed as the fix's. The task's docstring bullet lists only an undecodable record and one whose commit is gone. Add this case there, and to the list in `docs/cli.md` that Task 15 writes.

## Nice to Have

- **`task_4_plan.md`** — The `already_finished` bullet has the hand-off ask `round_is_finishing`, whose `push_answered` argument is required. `_hand_to_the_session` does not have that value today. Say which value to pass. `False` is enough: the record already says `owed` when an answered push belongs to the round's end, and `True` would make a round finished in another checkout, which has no record, look unfinished.
- **`task_7_plan.md` / `task_15_plan.md`** — Task 7 tells its implementer to report in the return when STOP, PAUSE or the kill switch does not stop such a round, "because Task 15 documents it". Task 15's implementer never sees that return. Its verification bullet already points it at the suite, so the suite's docstring is the better place for that note.
