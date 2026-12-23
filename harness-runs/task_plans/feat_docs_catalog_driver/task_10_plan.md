### Task 10 — Commit an entry, or leave it open with its cause

**Goal:** Implement the graph's `save` and `leave` nodes: one pushed commit with the document, its ticked box and its records, or an entry left open whose cause the log names.

**Depends on:**

- Task 1: the commit kind `docs-catalog-document`, whose first `--path` is the document and which adds the checklist itself.
- Task 4: `checklist_entries`, whose entries have `line`, `ticked` and `digest`.
- Task 5: `with_box(text, entry, *, ticked)`.
- Task 6: in `host/docs_progress.py`, `TargetProgress`, with `reports`, `gaps`, `cause`, `summary` and `review_path`; `document_fits(repo_root, record) -> bool`, whether a record past `open` still fits the document on disk; and `UNREVIEWED_STEP`, ready to commit although the review could not be made.
- Task 7: `CatalogState`, with `target` (its `slug`, `path`, `digest` and `line`) and `left`.
- Task 8: in `host/docs_files.py`, `report_entries(record, *, branch)` and `ending_entries(record, *, branch, state_dir)`, the `needs_review.md` lines for the reported instructions and for a review still failing or not made, and `append_parity_gaps(repo_root, state_dir, *, slug, gaps)`.

**What the next launch relies on.** Task 9's `next` answers `save` for a record at `passed`, at `unreviewed`, and at `failed` after three revisions, but `review` for one at `written`. `save` therefore turns a `written` record into an `unreviewed` one before it does anything else.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py` (new)
- `devscene-flow-host/tests/test_catalog_commits.py` (new)

**Source:** `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`, whose `save` this follows.

**Work:**

- [ ] Add `CatalogCommits(…)` with async `save()` and `leave()`, each answering only `Completed`. `save` finds its entry from the progress record, so a fresh drive can run it. With no record at `written`, `unreviewed`, `failed` or `passed` that describes an open entry and for which `document_fits` holds, it answers `recheck` and writes nothing.
- [ ] In `save`, in this order: store a `written` record, whose review could not be made, as `unreviewed` with its `cause` kept; append `report_entries`, then `ending_entries`, to `needs_review.md`; append the gaps; tick the box last; then commit through `commit_artifact_twice` with the push. The paths are the document, `needs_review.md`, `parity_gaps.md` and the entry's review folder. Count the commit as landed when `HEAD`'s checklist holds this entry ticked at the same line. Landed, or nothing to commit, clears the record and answers `committed`.
- [ ] When the commit is refused twice, or the record, a register or the checklist cannot be written: open the box again, unstage the paths, keep the document and the progress record as they then are, set `state.left` and answer `left`. The next launch then tries the commit again with no new writing and no new review, so the register line already written stays true.
- [ ] In `leave`, which follows a writer that failed: put the document back to `HEAD`, set the record back to `open` with its `reports` kept, so the next launch starts the entry over, set `state.left` and answer `left`. Both ways narrate `docs: entry <slug> stays open: <cause>`, a refused commit's cause opening `commit refused — `. Narrate a landed commit and a push that did not land as the docs phase does, with `docs` in place of `D`.
- [ ] Test against a stub wrapper and real git: each kind of ending and its register entry, the exact wrapper call, a commit refused once and then landing, one that landed although the wrapper reported an error, both ways of leaving an entry, and a second call after each. For a review that could not be made, test that the record is `unreviewed` before the register changes and after a commit refused twice, and that a second `save`, also one after a drive that ended once the register was written, commits with that one register line.

**Verification:**

- `devscene-flow-host/tests/test_catalog_commits.py` passes.
- After every answer but `committed`, the entry's box is open on disk.
- No register is written while the record is at `written`.

**Deviations from plan:**

- **Assumption:** `leave` also keeps the record's `cause` when it sets the record back to `open`, so a second call narrates the same line. Reversible: Task 9's `next` drops it when the entry starts over.
- **Assumption:** `leave` takes the entry from the progress record, and from `state.target` when no record can be read. With neither, it narrates Task 9's `docs: the checklist's open entries stay open: <cause>`. Reversible: it is one branch in `leave`.
- **Assumption:** `CatalogCommits` takes an `Observations`, because the shared `report_push` needs one; it writes no observations file. Reversible: it is one constructor argument.
