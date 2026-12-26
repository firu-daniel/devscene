### Task 10 — Prove the user's changes survive the docs phase

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during the documentation phase, but for the cases the documentation names.

**Depends on:** Task 7's planted run with `main_checkout`, its stand-in session and its cuts. The rules of Tasks 3 and 4, restated:

- Before the survey and before the list's first commit the run looks at the target list alone. Before each step on a document it looks at the list, the documents still to be written, the `INDEX`, `needs_review.md` and the review folders of the list's targets.
- A change of the user's in one of them is asked about with nothing touched. The answer has the files checked again, so the run asks for as long as the change stands.
- Any other file is neither named nor touched.

### Targets

- `devscene-flow-host/tests/test_terminal_docs_phase_users_changes.py` (new)

**Work:**

- [ ] Changes the phase has no business with: a modified, a new, a deleted, a staged, a renamed and an ignored file, among them a document no target names, made before the phase and between two calls, through a survey, two documents and the `INDEX`. Each is at the end as the user left it and in no commit.
- [ ] Changes the phase would touch: an untracked draft at a target's path; an edited document before its writer goes out; one edited after its review passed; an edited `INDEX`; a line of the user's in `needs_review.md`; a note in a review folder; a word changed in the target list; a box ticked by hand on a target not yet begun, and on the one whose writer was interrupted, whose half-written document is in no commit. Each is asked about before it is lost or committed, stays asked about when the answer changes nothing, and lets the run go on once the user committed it or moved it away.
- [ ] A writer whose answer names a file the user had open keeps that file's bytes. The same answer over a file the writer made has it put back.
- [ ] An edit of the task prompt while a writer is out and while a reviewer is out: the owed return is taken, the edit is screened and committed alone, and the run goes on with the open step. An unsafe edit ends the run.
- [ ] Each case that cannot be told apart, with what happens to the edit: the cases listed in the docstring of `host/docs_phase_changes.py`, and a headless run that takes over in a run copy, which puts back or commits the user's change in these files without asking.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization, but for the headless takeover, which happens in a run copy.
- A file's bytes, mode and index state are compared, not only its presence.
- In every asked case the question names the path, and no commit was made between the question and the answer.

**Deviations from plan:**

- One more case that cannot be told apart, which the docstring of `host/docs_phase_changes.py` does not list: an untracked file the user makes under `docs.root` while a writer is out is deleted when that writer's answer names it in place of its own document. `users_paths` is what was uncommitted at the hand-out, so the file reads as the writer's. The suite asserts it and its docstring says so. No source file is changed, since this task's target is the suite alone.
- **Assumption:** the tick by hand on a target at `refused` is made after a process killed at the commit of the skip, because the run closes such a target in the same call that refuses it, and no agent or question comes between. Reversible: only that case's setup rests on it.
