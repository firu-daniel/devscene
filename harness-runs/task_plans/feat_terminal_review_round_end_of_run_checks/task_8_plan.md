### Task 8 — Prove the user's changes survive a round's checks

**Goal:** No change of the user's is committed with a fix at the end of a typed round, in a run copy and in the main checkout, and what the round itself left uncommitted does not hold a fix up.

**Depends on:**

- Task 2: at a typed round's end, a fix record that an older run left is dropped before the checks.
- Task 3 and Task 4: the round's own uncommitted closing files are left out of the question about uncommitted changes.
- Task 6: `RoundPlanningRun(…, checks=[PlantedCheck(name, check, fix)], main_checkout=…)`, whose wrapper takes the commit kind `end-of-run-fixes`.

**What is there.** `tests/test_terminal_closing_users_changes.py` proves for a task run that a change is asked about while it stands, that a correction left uncommitted after a question stays the user's, and what cannot be told apart. The step that decides these is the same for a round. What is a round's own is which leftovers count as the run's, and what an earlier run on the branch left.

### Targets

- `devscene-flow-host/tests/test_terminal_review_checks_users_changes.py` (new)

**Work:**

- [ ] With a changed file the fix would rewrite and another one: the question names the check and both files, and no fix ran. After the user has committed one and moved the other away, the answer lets the fix run, and its commit holds the fix's file alone. Run this case in a run copy and with the main checkout as the worktree.
- [ ] With the commits of all four closing files and of the run reports record refused, the fix is made and committed with no question, and those files stay uncommitted and in no commit. The round is a second one, so that its section and its block are not a task run's.
- [ ] The same, with the round's summary edited by the user outside the run's section: the question names that file alone.
- [ ] A task run's fix cut short on the same branch leaves its record. A round is then typed to its end, and the user changes a file in between. The round's fix asks about that file, and neither it nor a workflow file the user changed is committed or put back.

**Verification:**

- `test_terminal_review_checks_users_changes.py` passes. Each case compares the bytes and git's status of what the user changed with what they were when the user had changed it.
- The docstring lists what cannot be told apart at this point and names the case that proves each, in this suite or in `test_terminal_closing_users_changes.py`.
- The last case fails when Task 2's drop of the older record is taken out. Establish that by reading the step's path, without editing the source for it.

**Deviations from plan:**

- No agent of a round reports to the run reports record, so the second case plants that record as one an earlier task run left, with its digest noted, instead of having the round write it.
- A call that ends by itself drops the round's observations block whose commit was refused (`host/observations.py` → `finish`). The block is therefore asserted in the cases whose call is killed after the round's last tick, and the case that runs through in one call asserts the summary's section alone.
- Two cases were added for the docstring's list of what cannot be told apart, since no existing case proves them at this point: an edit inside the round's uncommitted summary section, and a change beside an older run's record that cannot be decoded.
- An observation entry in the round's own words is also not told apart. `test_terminal_review_closing_users_changes.py` proves it, so the docstring names that suite under *"Deliberately not covered"*.
