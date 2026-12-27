### Task 11 — Prove the user's changes survive a round's gates

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during a round's gates, but for the cases the documentation names.

**Depends on:** Task 7's planted round with `main_checkout`, its stand-in session and its cuts. The rules of Tasks 1 and 2, restated:

- The plan's commit takes the gate round's index, findings folder and review folder. A change of the user's under one of them is asked about before the gate round starts and after it failed, every time while it stands.
- A file both changed is asked about once before a commit, then taken as it is.
- The commit of a fix leaves out every file that was uncommitted when its first agent went out.
- What an interrupted fix changed is put back with a copy, except its own review files. Of an interrupted plan only its own files are put back, except its reviews.
- An edit of a review file or of the task prompt is the user's. It is screened before the next agent starts, committed again when a commit already holds the file, and an open step is then done again whole.

**The model to follow** is `test_terminal_gates_users_changes.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_gates_users_changes.py` (new)

**Work:**

- [ ] Changes the gates have no business with: a modified, a new, a deleted, a staged, a renamed and an ignored file, in and outside the state directory, made before the gates, during the interactive tests and between two calls, through a fail, a plan, two fixes and a pass. Each is at the end as the user left it and in no commit.
- [ ] A change under the plan's own files, before the round starts and while it runs, asked about until it is committed or moved away, with the round not started again after the answer. One in a file of the task run's or of an earlier round's test fix plan is not asked about.
- [ ] A file the user and an implementer both changed; the index of a plan edited between two fixes; a tick set by hand; a review file of the fix that the user edited.
- [ ] A cut at an implementer, at a layer reviewer and at the plan's writer with the user's files around: only what came after the hand-out is put back.
- [ ] An edit of a review file of this round, of an earlier one and of the task prompt, each while a round runs, while the writer is out, and between two fixes. An unsafe edit ends the round. A newer review file changes nothing.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization.
- A file's bytes, mode and index state are compared, not only its presence.
- Each case the documentation lists as one the run cannot tell apart has a test that shows what happens to the edit: made while an agent is out, after a session ended with one out, after a call was killed just before one went out, and before a session takes over from a headless run.
- A verdict is kept over the user's uncommitted files while nothing outside the state directory changed since the round started, and not otherwise.

**Deviations from plan:**

- **Assumption:** every case runs as the branch's second user-review round, so that this round's review file, an earlier one and a newer one are told apart in one planted run. Reversible: it is one constant and the literals beside it.
- Added beyond the work list, because Task 21 documents it: what a headless run does with the user's edits when it takes over the gates. Over an unfinished fix it discards them, but for a new file under the state directory. Over an unfinished test fix plan it asks about a modified tracked file, and new files go into its next commits, one outside the state directory into the first fix's commit.
