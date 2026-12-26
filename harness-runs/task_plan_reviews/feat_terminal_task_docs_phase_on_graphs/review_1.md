# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — a box ticked by hand on the target in work counts as the run's own tick**
   The `[x]` rule accepts any record that describes the target, "whatever the record's step". The run never leaves a tick beside a record at `open`: `host/docs_document_commits.py` → `save` ticks only after `_still_there`, which needs `written`, `failed` or `passed`, and a refused commit moves the record to `refused`. A tick beside an `open` record was therefore set by hand.
   That state is easy to reach. `host/docs_next_target.py` → `_start` writes the `open` record before the writer goes out, so it stands after a STOP, a PAUSE or a session that ended with the writer out. When the user then ticks that box, `run_made_list` answers `True` and no guard asks. `_cut_short` turns the `open` record into `passed` over whatever is on disk, and `save` commits it. After an interrupted writer that is a half-written document, committed without a review.
   Task 10 ("a box ticked by hand. Each is asked about before it is lost or committed") and Task 12 ("a box ticked by hand is asked about") promise the opposite. The docstring list of cases that cannot be told apart does not name a tick beside a record at a later step either, although there the two really look alike.
   **Raised against:** "but only when the record describes it (`docs_progress.py` → `describes`), whatever the record's step: a commit refused twice leaves the tick with a `refused` record."
   **Must hold:** `run_made_list` answers `True` for an uncommitted `[x]` only when the record describes the target and its step is one the run can leave beside a tick, which `open` is not. Every tick set by hand that still passes is named in the docstring as a case that cannot be told apart, with what happens to the document.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2's `[x]` rule, then a user who ticks the box of the target whose writer was interrupted gets the half-written document committed as finished, with no review and no question.
   **Fix:** In `task_2_plan.md`, require a record that describes the target and whose step is not `open`. Keep `written`, `failed`, `passed` and `refused` accepted. Add a refused case to `**Verification:**`: a tick whose record describes the target at `open`, for a listed target and for the added index. Add to the docstring bullet a third case: a tick set by hand on the target whose record is past `open`, which the run takes for its own and commits without the review still owed. In `task_3_plan.md`, change "Task 2's two cases" to match.

2. **`task_3_plan.md` — a version of a document the user only staged is lost without a question, and no list names the case**
   `docs_phase_changes` takes its changes from `uncommitted_changes`, which compares the disk with `HEAD` and never reads the index (`records/git_tracked.py`). A target's document that is staged with the user's text while the disk holds `HEAD`'s bytes is therefore no change, and the guard lets `next_docs_target` run. `host/docs_next_target.py` → `_start` then calls `put_back`, whose first step is `git reset -- <path>` (`host/docs_files.py` → `unstage`), so the staged text is dropped from the index. The same holds for the `INDEX`.
   `host/users_changes.py` states this gap for a docs catalog run under "Deliberately not covered". Task 3's docstring list does not name it, and Task 18 holds `docs/cli.md` to exactly that list, so the user is never told. The task prompt asks that a user's change is neither discarded nor committed "in the documents", and that the documentation lists the cases the run cannot tell apart.
   **Raised against:** "A change is a path of `uncommitted_changes`, less `stored_as_committed`."
   **Must hold:** A document of the phase whose index entry differs from `HEAD` while the disk does not is either asked about before `put_back` unstages it, or named in the docstring list, and so in `docs/cli.md`, with what happens to it.
   **Class:** Wrong behaviour
   **Failure:** If the running program reaches `next_docs_target` for a target whose document the user staged and then returned to `HEAD`'s text on disk, then `put_back` removes the staged version with no question, and no document names the case.
   **Fix:** In `task_3_plan.md`, either count a path whose index entry differs from `HEAD` as a change of the user's in `documents`, with a verification case, or add the case to the docstring bullet: a version of a target's document or of the `INDEX` that is only staged, which the run unstages. Tasks 10 and 18 already take their cases from that list.

## Should Fix
- **`task_9_plan.md`** — the twice-refused commit is proved for a skipped target only, and the kills name the list's first commit, a document's, a skipped target's and the tick of `Dd`. Add the `INDEX`'s commit to both, refused twice and killed before it lands, because its entry is on disk and not at `HEAD` at that moment.
- **`task_3_plan.md`** — a `refused` record written by `host/docs_next_target.py` → `_refuse` carries no digest and no `agent_out`. With the cause `CHANGED_CAUSE` the changed document is still on disk at that point. When a headless run is killed between that `next` and its `close`, the typed run that takes over asks about the document, where a headless one closes the target and goes on. Say which answer is meant, and list the case if the run asks.
