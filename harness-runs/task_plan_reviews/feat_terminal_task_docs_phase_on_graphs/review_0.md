# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — an entry the run added and then ticked is judged the user's edit**
   The replay rules cover an entry `HEAD` lacks (`with_index`, `with_missed`), and a mark only on an entry "open at `head`". Nothing covers an entry that `HEAD` lacks and disk shows as `[x]`, and the accepted cases name the added index only as "open and skipped".
   The run makes that state for every `INDEX`. `host/docs_next_target.py` → `_next` writes the added index entry to disk and commits nothing. The index's writer then goes out, and `host/docs_document_commits.py` → `save` → `_write_saved` ticks the entry on disk before its commit. When that commit is refused twice, the graph goes from `save` to `close`, whose guard (Task 4) reads the target list. A kill between the tick and the commit leaves the same state for the next run. A missed document reaches it too, when the commit that added its entry was refused and the document was then written.
   **Raised against:** "An entry open at `head` and `[x]` on disk is replayed with `with_written`, but only when the record describes it"
   **Must hold:** `run_made_list` answers `True` for every list the docs phase itself can leave uncommitted, including one whose added index or added missed document is `[x]` with a progress record that describes it, or `[-]` with its cause. An added entry that is `[x]` with no such record stays `False`.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 2's three replay rules, then after a twice-refused `INDEX` commit `run_made_list` answers `False`, and the guard before `close_docs_target` stops the typed run to ask the user about a target list the run itself wrote, where a headless run closes the target and goes on.
   **Fix:** In `task_2_plan.md`, state that an added entry is first replayed as open, and that its mark on disk is then replayed by the same `[-]` and `[x]` rules as an entry open at `HEAD`, the record condition on `[x]` included. Add accepted cases to its `**Verification:**` for the added index ticked with its record and for an added missed document ticked with its record, and a refused case for the added index ticked with no record.

## Should Fix
- **`task_9_plan.md`** — the twice-refused commit is proved for a skipped target only, and the kills name the list's first commit, a document's, a skipped target's and the tick of `Dd`. Add the `INDEX`'s commit to both, refused twice and killed before it lands, because its entry is on disk and not at `HEAD` at that moment.
