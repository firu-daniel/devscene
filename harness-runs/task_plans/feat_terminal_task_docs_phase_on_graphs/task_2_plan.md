### Task 2 — Tell a target list the run wrote from one the user edited

**Goal:** One function answers whether the uncommitted target list on disk is exactly what the docs phase itself would have made from `HEAD`'s list. It reads files only, so the answer also holds after a headless run stopped halfway.

**Why it is needed.** The docs phase leaves the list `<stateDir>/docs_catalog/<branch>_doc_targets.md` uncommitted on purpose in several places: after a survey, between a tick and its commit, after a refused commit of a skipped target, and while the `INDEX` is written. In the user's checkout an edit of the user's can stand in the same file.

**Where this task stops.** It judges the list alone. Task 3 uses it beside the documents, the register and the review folders, and Task 4 asks the user.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_list_changes.py` (new)
- `devscene-flow-host/tests/test_docs_list_changes.py` (new)

**Work:**

- [ ] `run_made_list(head: str | None, disk: str, *, branch: str, docs_root: str | None, run: str, record: TargetProgress | None) -> bool`. It rebuilds the text with the functions that write the list and compares it with `disk` as a whole, so the format has no second copy. A text either side cannot parse, and no `docs_root`, is `False`.
- [ ] `head` has no section of `run`: rebuild as `host/docs_survey_step.py` → `_written_after` does, from `section_text(disk, run=run)` through `with_section` and `with_taken_over`. A `disk` with no section of `run` is `False`.
- [ ] `head` has the section, with targets: start from `head` and replay what `disk` shows, in file order.
  - An entry `head` lacks is replayed with `with_index` when it is the index step (`is_index_step`), or with `with_missed` when its reason is `MISSED_REASON` over a slug of the section. Any other added entry is `False`. The replay adds the entry as those functions write it, whatever its mark on disk: open, or already `[-]` for a missed document with no path. An added entry that is open in the replay then takes its mark on disk by the next two rules, as an entry open at `head` does.
  - An entry open in the replay and `[-]` on disk is replayed with `with_skipped` and the cause on disk.
  - An entry open in the replay and `[x]` on disk is replayed with `with_written`, but only when the record describes it (`docs_progress.py` → `describes`) and its step is one the run can leave beside a tick: `written`, `failed`, `passed`, or `refused`, which a commit refused twice leaves. Any other tick was set by hand, and is `False`:
    - one with no record that describes it, because the run clears its record only after the commit that holds the tick, or after the entry is `[-]`;
    - one whose record is at `open`, because `save` ticks only a document whose record is past `open`. Such a record stands while a writer is out and after one was interrupted, so the document may be half written.
  - The run leaves an added entry ticked whenever the commit of its document did not land: `next` writes the index's entry to disk without a commit, and `save` ticks an entry before it commits.
- [ ] The docstring lists what cannot be told apart: an edit of the run's own section before its first commit; an entry set to `[-]` by hand with a cause; and a tick set by hand on the target whose record is past `open`. The run takes that tick for its own: at `written` it commits the document without the review still owed, at `failed` without the revision still owed, a revision cut short included, at `passed` it commits the document as it would have, and at `refused` it closes the target as skipped as it would have.

**Verification:**

- `test_docs_list_changes.py` builds each accepted text with the real edit functions: a first survey with no list at `HEAD`; one after another run's section, with targets taken over; an empty survey; a tick with its record; a skipped target; two skipped targets and a tick; a missed document `head` lacks with a path, open, skipped, and ticked with its record, and one with no path; the added index, open, skipped, ticked with its record, and ticked with its record at `refused`; a list with `\r\n` line endings.
- Each refused text differs from an accepted one by one edit: a word in an entry's reason after `HEAD` holds it, a line in another run's section, a tick with no record, a listed target ticked with its record at `open`, the added index ticked with no record, the added index ticked with its record at `open`, a tick whose record names another target, an entry added by hand, an entry removed, a text that is no list.

**Deviations from plan:**

- **Assumption:** where `HEAD`'s section of `run` is an empty survey, a case the Work leaves open, the answer is `True` only when `disk` equals `head`: the run writes nothing more to such a list. It is one line in `_replayed`, so it is reversible.
- The docstring names one more case that cannot be told apart: an entry added by hand exactly as the run adds the index or a missed document. The replay rule accepts it, since nothing in the text or the record shows who added it.
