### Task 11 — Prove interruptions, takeovers and the user's changes

**Goal:** Prove that a docs catalog run interrupted at any step goes on when it is started again, whichever way it ran before and runs next, and that it leaves the user's own changes alone in a run copy and in the main checkout.

**Depends on:** Task 10, whose `terminal_docs_run.py` plays a session over a planted `DocsCatalogRun` and whose `outcome_of(run)` gathers what a run left behind.

### Targets

- `devscene-flow-host/tests/test_terminal_docs_interruptions.py` (new)
- `devscene-flow-host/tests/test_terminal_docs_users_changes.py` (new)
- `devscene-flow-host/tests/terminal_docs_run.py`

**Work:**

- [ ] The stand-in learns to stop: after an agent was handed out, after it wrote its files but before its return was handed back, and inside a call, by the kill points `DocsCatalogRun` already has at a document commit, a summary commit and a fix commit, each before and after the commit landed.
- [ ] `test_terminal_docs_interruptions.py`: for every one of those points, in the screen, a write, a review, a revision, the `INDEX`, the summary and the end-of-run checks, the run is taken up again by the command typed again, by a headless drive, and, for a headless run cut at the same point, by a session. After each: no document committed before the cut has a second commit, no box is ticked in a commit without its document, and the finished run has the documents and ticks of an uninterrupted one.
- [ ] The stops, each asserted with its `go_on:` line and then continued: STOP, the kill switch and PAUSE placed while an agent is out, whose answer is kept; three overload returns; and a question left unanswered when the session ended, asked again by the next `run`, and also answered for a headless drive.
- [ ] A return handed back after a headless drive went on in between is refused, and the files that drive left are unchanged.
- [ ] `test_terminal_docs_users_changes.py`, each case once in a run copy and once with the main checkout as the worktree. The user has, one at a time: an unrelated edited file, a staged one, an untracked draft at a later entry's path, an edited `needs_review.md`, an edited document whose review has passed, an edit of the checklist made while an agent is out, and an uncommitted file when an end-of-run fix is due. After the run, or after the question and the user's commit, every byte of the user's is on disk or in the user's own commit, and none is in a commit of the run. The checklist edit alone is committed by the run, and only after a second screen; an unsafe one ends the run.

**Verification:**

- No case waits on a real backoff: `PD_BACKOFF_SECS` is `0`.
- Every kill leaves a real process killed, never a raised exception standing in for one, where the cut is inside a call.
- Each module's docstring lists the points it covers and names any it leaves out.

**Deviations from plan:**

- `devscene-flow-host/tests/docs_catalog_drive_run.py`, not a listed target, was changed in three places:
  - `kill_at_fix_commit` takes `landed`. It could only kill before the fix commit, and the plan asks for both sides.
  - The planted commit wrapper leaves a file staged before the call staged and out of its commit, as `commit-on-branch.sh` states of itself. The planted one committed the whole index, so the staged case would have tested the stand-in's fault.
  - The planted `.gitignore` also names the scratch directory and the stop and pause files, as an adopting repository's does. Without it a pause's own files would count as the user's changes at the end-of-run fix.
- **Assumption:** a headless drive is cut at the screen in one form only, since the screen's reviewer writes no file; reversible, one parameter.
- **Assumption:** the user's edit of a document whose review passed is made while its reviewer is out, because the review's answer and the commit are taken in one call; reversible, one case.
- Checked by breaking six rules in memory, one at a time, through the package's probe form: the user's changes not seen, a fix run over them, an edited checklist not seen, ticks not opened again, a stale return taken, and STOP read before the answer. The cases of each rule failed.
- The suites that import `docs_catalog_drive_run.py` and that this task did not write were not run: deferred to the Run gates phase.
