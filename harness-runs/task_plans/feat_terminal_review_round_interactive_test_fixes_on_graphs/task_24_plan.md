### Task 24 — Tell the user how the fixes run

**Goal:** Describe in the command-line documentation how a user-review round typed in a terminal has the findings of a failed test round fixed, for a reader who types the command and answers its questions.

**Depends on:** Tasks 5 to 9 and 16, whose behaviour it describes: the same series of calls goes from a failed test round through its fixes to the next one; each finding is fixed and reviewed layer by layer and committed alone; five failed reviews of a layer are asked about; from the third failed test round on the user is asked first; and a headless run that takes over puts a half-made fix back.

### Targets

- `docs/cli.md`

**Work:**

- [ ] **A user-review round typed in a terminal**: the opening no longer gives a part to the session. **The interactive tests.** says what happens after a failed test round, that no dev server runs meanwhile, and that the round goes on by itself. Remove the session's report from what the user is shown, and its notes from the paragraph on the observations.
- [ ] **What the round asks**: replace the questions the session asked itself with those of these fixes, each with what an answer does: an implementer's or a reviewer's question, a workflow change to push by hand, five failed reviews of one layer, a commit or push that failed or was held, and a list that cannot be read. Each is in a file, comes back until it is answered, and goes on in the same session.
- [ ] **What ends the round with no question** and the `reason:` table above it: STOP, the global kill switch, PAUSE and an overload stop the round during these fixes as during its other fixes, with the file to delete named. Remove the note that this part stops without a `reason:` line.
- [ ] **The user's own changes** and what is said of interrupted runs: a change of theirs is left out of these commits, and the sentences that they take every changed file go. List the cases the round cannot tell apart, in the words of the section on its other fixes, with those of these fixes: an edit made while an agent is out; what a session of an earlier version left uncommitted; and what a headless run that takes over drops together with a started fix.
- [ ] The other places that name this exception: the overview of who calls `flow-walker.sh`, the paragraphs on a stop during the interactive tests, **Changing routes.**, and the clean-up commands, where the two scratch folders stay as leftovers of an earlier version.

**Verification:**

- `git grep -nE "but for the fixes|part is the session's|session has (them|the findings|its findings)|asks you itself" -- docs/cli.md` prints nothing.
- Every command the changed passages tell the user to run stands in a fenced block of its own, one command per line.
