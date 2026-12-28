# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_9_plan.md` — the parser's own suite, which tests the removed verb, is in no task's targets**
   Task 9 removes the `observations` verb from `commands/arguments.py`. `devscene-flow-host/tests/test_arguments.py` holds the parser's cases for that verb: the constant `_OBSERVATIONS`, `test_observations_parses` and the nine rows of `test_each_refusal_of_observations`. Task 9's `### Targets` names only `test_flow_walker.py` and `test_observations.py`, and no other per-task file or the story index names `test_arguments.py`. Task 9's `git grep` does not reveal it either: none of its patterns occurs in that file.
   **Raised against:** "`devscene-flow-host/tests/test_flow_walker.py`, `devscene-flow-host/tests/test_observations.py`"
   **Must hold:** Every existing test that the removal of the verb breaks is a target of the task that removes it, with its work stated.
   **Class:** Wrong build
   **Failure:** If the implementer does "Remove the verb from the parser, the command and `terminal_run.py`" with the targets listed, then `test_observations_parses` and the cases of `test_each_refusal_of_observations` in `devscene-flow-host/tests/test_arguments.py` fail in the full suite, and no task repairs them.
   **Fix:** In `task_9_plan.md`, add `devscene-flow-host/tests/test_arguments.py` to `### Targets`, and extend the **Tests** bullet: remove `_OBSERVATIONS`, `test_observations_parses` and `test_each_refusal_of_observations`, keeping on another verb any refusal only those rows proved. State which suite holds the one case that `observations` is refused as an unknown subcommand.

2. **`task_2_plan.md` — a refused first commit of the observations file leaves the round's entries to the next round**
   Task 2 gives `Observations.users_edit` the round's label and derived entries, "none by default", and passes them only from `users_closing_changes`. `Observations.finish` also calls `users_edit()`, for a target with `users_checkout`, and no task changes that call. When `HEAD` holds no observations file, `put_back` leaves the refused file on disk (`_put_back_committed` returns `False`), with the round's derived block in it. `finish` then drops the held entries and calls `users_edit()` with no label. `_only_adds` accepts a bare heading only for `SECTION_HEADING` or the closing label, so the round's label counts as the user's edit. `finish` logs `EDITED_LINE` and returns without committing. The recorded entries and the notes stay in the record, `R5o` is already ticked, and the next round's `Observations.start` recovers them. A branch whose task run was semi-autonomous has no such file at its first round, because that flow writes no observations. Task 8 states the opposite result, "The end of the call commits the recorded entries and the notes again", and owns no source file.
   **Raised against:** "`users_edit` takes the round's label and its derived entries, none by default."
   **Must hold:** After a refused commit of a round's observations, `finish` recognises the block this drive wrote as the run's own, whether or not `HEAD` holds the file, and still judges a real change in the file as the user's.
   **Class:** Wrong behaviour
   **Failure:** If the flow host runs `Observations.finish` after a refused `commit_observations` in a typed round that derived an entry, on a branch whose `HEAD` holds no observations file, then it reports the run's own block as a change of the user's, commits nothing, and the next round's file gains this round's entries and notes.
   **Fix:** In `task_2_plan.md`, add to the `observations.py` work that `finish` hands `users_edit` the labels and entries of the held blocks this drive wrote, taken before it drops them. Add a `test_observations.py` case: a typed target, no file at `HEAD`, a held round block and a recorded entry, the first commit refused. `finish` then commits the recorded entry without the block, logs no `EDITED_LINE`, and leaves nothing for a later `start` to recover; the same case with a line of the user's added is left uncommitted.

## Should Fix
- **`task_6_plan.md` — the existing cases of `test_round_planning_run.py` that end at `next: R5s` are not mentioned.** Ten of its assertions expect a hand-over at `R5s`, which stops being true with Task 5. The file is a target of Task 6, whose own test run will show them, but neither its Work nor its Verification says how they are to end. State it as Task 7 does for its suites: inside `stops_after`, or at the first open entry after `R5o`.
- **`task_1_plan.md` — a round's note that equals an earlier round's note in all four lines is dropped.** `add_note` adds nothing when an equal entry is anywhere in the file, an earlier round's section included, so a generic note that recurs word for word in round 2 is lost. Limit the comparison to what an interrupted takeover of this round can have left, or name the case under "Deliberately not covered".
