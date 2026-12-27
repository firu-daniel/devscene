### Task 10 — Prove the user's changes survive a round's docs phase

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during a typed round's documentation phase, its end and its switching off included, but for the cases the documentation names.

**Depends on:** Task 6's planted round with `main_checkout`, its stand-in session and its cuts. The rules, restated:

- Before the survey and the list's first commit the run looks at the target list alone. Before each step on a document it also looks at the documents still to be written, the `INDEX`, `needs_review.md` and the review folders of the round's targets.
- A change of the user's in one of them is asked about with nothing touched, for as long as it stands. Any other file is neither named nor touched.
- Before `R5d` is resolved the run returns only its own leftovers to the last commit.
- A review file or the task prompt that changed is screened, then committed as the round's start commits it.

**The model to follow** is `test_terminal_docs_phase_users_changes.py`, the same suite for a task run.

### Targets

- `devscene-flow-host/tests/test_terminal_review_docs_users_changes.py` (new)

**Work:**

- [ ] Changes the phase has no business with: a modified, a new, a deleted, a staged, a renamed and an ignored file, among the sources, among the documents no target names and in the review folder of no target. They are made before the phase and between two calls. Each is at the end as the user left it and in no commit.
- [ ] The same changes at each way the phase ends: after the last document, after a survey with nothing to write, after a failed survey, over a list that does not parse, and when the phase is switched off and the answer leaves it off.
- [ ] Changes the phase would touch: a draft at a target's path, an edited document before its writer goes out and after its review passed, an edited `INDEX`, a line in `needs_review.md`, a note in a review folder, a word changed in the round's section and in an older one, and a box ticked by hand. Each is asked about before it is lost or committed, and lets the round go on once the user committed it or moved it away.
- [ ] An edit of a review file and of the task prompt while a writer and while a reviewer is out: the owed return is taken, the edit is screened and committed alone, and the round goes on with the open step. An unsafe edit ends the round.
- [ ] Each case that cannot be told apart, with what happens to the edit: those the docstring of `host/docs_phase_changes.py` lists, a file made while a writer is out whose answer names it, and a headless run that takes over in a run copy, which puts back or commits the user's change without asking.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization, but for the headless takeover, which happens in a run copy.
- A file's bytes, mode and index state are compared, not only its presence.
- In every asked case the question names the path, and no commit was made between the question and the answer.
- A failure of a rule in the source is fixed in `host/docs_phase_changes.py` or `host/open_docs_step.py` and reported as a deviation.

**Deviations from plan:**

- No rule failed, so `host/docs_phase_changes.py` and `host/open_docs_step.py` are unchanged.
- Added to the listed work: edits of the phase's own files (a target's document, the `INDEX`, the register, a review folder and the list) at the ends where the phase no longer touches them. Nothing asks about them there, so the clean-up alone decides what happens to them. The list is left out after a survey with nothing to write, whose commit asks about it.
- Over a list that does not parse no agent goes out and nothing is asked, so there is no point between two calls: the changes there are made before the phase only.
- A target whose commit was refused twice, killed before the commit of the skip, ends with other commits than in a task run, for the reason Task 9 records: the round starts again at `check`. The next document's commit carries the mark, and the review file left over is committed at the end. With a tick set by hand the target is closed in a commit of its own.
- **Assumption:** the model's cases of a tick set by hand at the ledger's docs entry are left out, since the plan does not list them and the ledger is the run's own record. Reversible: cases can be added to this file.
- **Assumption:** the round at work is the second one, so that an older section and an earlier review file exist. A list `HEAD` does not hold is left to the task run's suite. Reversible: a case can plant the round with no section.
