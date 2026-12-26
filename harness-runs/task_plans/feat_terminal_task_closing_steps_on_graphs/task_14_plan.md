### Task 14 — Prove the user's changes survive the closing steps

**Goal:** Prove, in a run copy and in the main checkout, that no change of the user's is discarded or committed during the closing steps and the end-of-run checks, but for the cases the documentation names.

**Depends on:** Task 9's planted run with `main_checkout`, `closes` and `checks`. The rules of Tasks 4 to 7, restated:

- Before a step writes or commits its file, the run looks at that file alone: the statistics, the observations, the digest or the summary. A change of the user's there is asked about with nothing touched, and again for as long as it stands.
- Before the first end-of-run fix the run asks about every uncommitted change that is not its own leftover. When every check passes, nothing is asked.
- Any other file is neither named nor touched.

### Targets

- `devscene-flow-host/tests/test_terminal_closing_users_changes.py` (new)

**Work:**

- [ ] Changes the closing steps have no business with: a modified, a new, a deleted, a staged, a renamed and an ignored file, made before the steps and between two calls, with checks that pass. Each is at the end as the user left it and in no commit.
- [ ] A change in each of the four files, before its step and between its write and its commit. Each is asked about before it is lost or committed, stays asked about when the answer changes nothing, and lets the run go on once the user committed it or moved it away.
- [ ] The checks: a fix due while the user has a change in a file the fix would rewrite and in one it would not; a correction left uncommitted while answering, which stays the user's when the checks then pass; a leftover of a refused commit, which is not asked about, the run reports record `<branch>_reports.json` among them with every commit of it refused; and that record edited by the user, which is asked about.
- [ ] An edit of the task prompt while the writer is out, and one after the last step: the owed return is taken, the edit is screened and committed alone, and the run goes on. An unsafe edit ends the run.
- [ ] Each case that cannot be told apart, with what happens to the edit: those the docstrings of `host/closing_files.py` and `host/end_of_run_step.py` list, a tick set by hand at `Ds` to `D`, and a headless run that takes over in a run copy, which asks about none of these files.

**Verification:**

- Every case runs in both kinds of checkout, by parametrization, but for the headless takeover, which happens in a run copy.
- A file's bytes, mode and index state are compared, not only its presence.
- In every asked case the question names the path, and no commit was made between the question and the answer.
- An observation the run could not commit because the user had edited the file is named in a note and still in the record.

**Deviations from plan:**

- Two cases besides the headless takeover run in a run copy alone, because a headless drive comes first in them: the digest such a drive left, and the statistics of a writer it started.
- **Assumption:** "between its write and its commit" is a call killed at that commit, since both nodes run in one call and nothing else lets the user act between them. Reversible: one helper of the new suite.
- **Assumption:** "after the last step" is an edit made once a call was killed right after the summary's commit landed. The edit is then screened by the next `run`, before the checks. Reversible: one helper of the new suite.
- Added, from the "Deliberately not covered" list of `host/closing_files.py`: a version of a closing file that is only staged is dropped, and is in no commit.
- The clock of both commands is replaced by one that moves a minute per reading, as in `test_terminal_closing_interruptions.py`.
