### Task 15 — Document a round's checks for the user

**Goal:** `docs/cli.md` §5, **A user-review round typed in a terminal.**, tells the user what happens at the round's checks: what is asked, what becomes of their own changes, how a newer review file waits and what to do instead of waiting, and when a stop still works.

**Depends on:** Tasks 1 to 4 for the behaviour, and Task 7, whose suite `devscene-flow-host/tests/test_terminal_review_checks_interruptions.py` shows what STOP, PAUSE and the kill switch do beside an answer. The facts to state:

- With `R5` ticked the round goes straight on to the main checkout's `endOfRunChecks`. It is over when all pass or none is configured.
- Any answer runs the checks again, in the same session. A first fix does not start over an uncommitted change of the user's.
- A review file that waits uncommitted is such a change too, so a fix that is due asks about it. Committing it is enough, and it still waits.
- A headless run starts the newer round at once, and the older round's checks are then not finished. A fix it had left uncommitted is asked about as a modified file when git tracks it.
- Whether a round still owes its checks is known only in the checkout it ran in.

**The form to follow** is the task run's part of the same section, which already has the checks. Cite it where the round is alike, and write out only what differs.

### Targets

- `docs/cli.md`

**Work:**

- [ ] The opening of the section, **What you see at the end.**, **Starting again.** and the sentence there on a finished round typed again: the checks are part of the round. The session also shows what the checks fixed and which fixes were not pushed. A finished round typed again applies them once more, so it can fix and commit files or ask, and says that it was already finished; one that only had its checks left does not say so.
- [ ] **What you are asked.**: an item on the end-of-run checks, citing [`config.md`](config.md) §5 for the questions. **What ends the round with no question.**: when STOP, PAUSE and the kill switch still stop a round that has reached its checks. A file placed while the checks run no longer stops that call; one that is there when a command starts, also after an answer, stops the round, and the next command goes on with it. Replace the sentence that a file placed after the last commit stops nothing.
- [ ] **Your own changes during the closing steps.** and **When the run cannot tell your edit from its own.**: an item for the checks in each. The second lists every case: an edit made while a fix is unfinished; a file under a git filter driver; an edit inside a section the run left uncommitted; statistics a headless run left uncommitted, which count as the user's; and a file one of the round's agents changed and no commit took, which counts as the user's too.
- [ ] **A newer review file.**: it waits until the checks have passed, also when a question is answered, when a call was cut off and when the command is typed again. Then say what a user can do who does not want to wait: correct what the check reports and answer; take the check that cannot pass out of the main checkout's `endOfRunChecks`; or start a headless run, which goes to the newer round at once, with what is then lost.
- [ ] **Changing routes.**: a session or a headless run that takes over at the checks, a headless run that starts a fix over uncommitted changes as in a task run, and **On another machine**, where a newer review file starts its round at once.

**Verification:**

- `git grep -nE "no end-of-run|gets no" -- docs/cli.md` finds no sentence about a round.
- Each statement about a stop agrees with the case in `test_terminal_review_checks_interruptions.py` that shows it.
- Every command an adopter is told to run stands in a fenced block of its own, one command a line.
- The parts on a task run and a docs catalog run keep their text.

**Deviations from plan:**

- The plan has a headless run that takes over at the checks start a fix over uncommitted changes as in a task run. In a round it first asks about a changed file git tracks, unless a record of a fix stands (`test_user_review_end_of_run_drive.py` → `test_with_no_record_a_modified_file_of_a_finished_round_parks_the_launch`; `host/engine_run.py` → `_left_by_an_earlier_drive`). The text says so.
- `docs/cli.md` §5, the paragraph **Two families land in `scriptsDir`**, said that the flow host drives a round *"through its improvement observations"*. Corrected to the whole round but its interactive tests, although no Work item names it.
- The text adds that the newer round's own checks do not run while a question of the older round's checks is open. This rests on reading `host/end_of_run_step.py` → `run_end_of_run_step`; no test shows it across two rounds.
