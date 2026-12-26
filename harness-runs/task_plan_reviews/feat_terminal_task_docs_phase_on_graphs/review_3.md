# Task plan review — round 3

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_3_plan.md` — the docstring case does not say what happens to a version of a document staged after the run started on it**
   The case now covers a staged version while the disk "holds the run's own text", but for a document or the `INDEX` it names one effect only: "the run unstages a document or the `INDEX` when it starts on it". A version staged later, between two calls while the document is being reviewed, meets no `put_back` on the way to `save` (`host/docs_next_target.py` → `_step`). It is replaced with the disk's text when `save` commits the document, or unstaged when that commit is refused or the target is closed as skipped (`host/docs_document_commits.py` → `save`, `close`). The case itself is named, so only the description of its effect is incomplete, in the docstring and in the `docs/cli.md` text Task 18 takes from it.
   **Fix:** In the same clause, say that a version of a document or of the `INDEX` staged after the run started on it is replaced with the disk's text by that document's commit, or unstaged when the commit is refused or the target is skipped.
