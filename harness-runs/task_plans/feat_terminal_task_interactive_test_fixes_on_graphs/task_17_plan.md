### Task 17 — Tell the user how the fixes run

**Goal:** Say in `docs/cli.md` §5 how the fixes of a failed round run in a task run typed in a terminal, what the user is asked, and which of their changes the run cannot tell from its own.

**Depends on:** Tasks 7 and 9, which made the behaviour this text describes:

- After a failed round the flow host has each finding of the list fixed, in order, each by an implementer the session starts, each with its own commit, tick and push. The next round follows. No dev server runs meanwhile.
- After the third failed round, and each later one, the run asks first. Any answer has the findings fixed; `E` marked `[-]` and committed before the answer ends the tests.
- The user's changes, the questions, STOP, PAUSE, the kill switch and an overload are treated as in the run's other fixes.

### Targets

- `docs/cli.md`

**Work:**

- [ ] The paragraph under the table of `reason:` values, the paragraph on STOP and PAUSE during the interactive tests, and the opening of **A task run typed in a terminal.**: no part of a task run is the session's any more, and a halt during these fixes works as during any other fix. Also correct the sentence that opens *"These rules hold for the flow host's part"*.
- [ ] **The interactive tests.** → *A failed round.*: describe the fixes as above, and that they are not reviewed one by one.
- [ ] **What you are asked.**: the entries on an implementer's blocker, a workflow change and a failed or held commit or push hold for these findings too. Add the round's list that cannot be read, or whose entry points at no file: put it right, then answer.
- [ ] **Your own changes.** and **When the run cannot tell your edit from its own.**:
  - remove the item that says that the session's commit of a fix takes every changed file, and have the items on fixes name the list of a failed round beside the other indices;
  - an edit made while an implementer is out, or between an interruption and the next typed command, counts as the run's, as for other fixes;
  - what a session left uncommitted that had begun a list in the way of an earlier version counts as the user's, and so does what an implementer left who was out when `E` was marked by hand;
  - where the closing steps are described, correct what is said of the notes the session made while it had findings fixed.
- [ ] **Changing routes.**: a headless run that takes over in the middle of these fixes marks the tests skipped and starts no fix. The open findings stay unfixed, and `E` stays skipped for a session after it.

**Verification:**

- `git grep -nE "session (then )?has (the|a|its) .*(findings|fixe)|session's commit of a fix" -- docs/cli.md` prints no line about a task run.
- Every bold item the text refers to by name exists.

**Deviations from plan:**

- The entry on a commit or push under **What you are asked.** is kept as it is and now covers these findings, as the plan asks. Its words "a push that failed" are wider than the code: `host/planning_functions.py` → `push_outcome` notes an ordinary failed push and goes on, and asks only when a push is held or the branch is gone. This was so before this task and holds for every step, so it is not corrected here.
- The text also says that what an implementer left counts as the user's when a headless run marked `E`, as `devscene-flow-host/README.md` states. The plan names the mark by hand alone.
