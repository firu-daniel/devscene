### Task 10 — Commit an entry, or leave it open with its cause

**Goal:** Implement the graph's `save` and `leave` nodes: one pushed commit with the document, its ticked box and its records, or an entry left open whose cause the log names.

**Depends on:**

- Task 1: the commit kind `docs-catalog-document`, whose first `--path` is the document and which adds the checklist itself.
- Task 4: `checklist_entries`, whose entries have `line`, `ticked` and `digest`.
- Task 5: `with_box(text, entry, *, ticked)`.
- Task 6: `TargetProgress`, with `reports`, `gaps`, `cause`, `summary` and `review_path`.
- Task 7: `CatalogState`, with `target` (its `slug`, `path`, `digest` and `line`) and `left`.
- Task 8: `append_parity_gaps(repo_root, state_dir, *, slug, gaps)`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py` (new)
- `devscene-flow-host/tests/test_catalog_commits.py` (new)

**Source:** `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`, whose `save` this follows. Share its choice of register entries rather than copying it.

**Work:**

- [ ] Add `CatalogCommits(…)` with async `save()` and `leave()`, each answering only `Completed`. `save` finds its entry from the progress record, so a fresh drive can run it. With no record that fits an open entry and its document it answers `recheck` and writes nothing.
- [ ] In `save`, in this order: append to `needs_review.md` the reported instructions, then a review still failing or a review not made, with the docs phase's own entry texts; append the gaps; tick the box last; then commit through `commit_artifact_twice` with the push. The paths are the document, `needs_review.md`, `parity_gaps.md` and the entry's review folder. Count the commit as landed when `HEAD`'s checklist holds this entry ticked at the same line. Landed, or nothing to commit, clears the record and answers `committed`.
- [ ] When the commit is refused twice, or a register or the checklist cannot be written: open the box again, unstage the paths, keep the document and the progress record as they are, set `state.left` and answer `left`. The next launch then tries the commit again without writing the document again.
- [ ] In `leave`, which follows a writer that failed: put the document back to `HEAD`, set the record back to `open` with its `reports` kept, so the next launch starts the entry over, set `state.left` and answer `left`. Both ways narrate `docs: entry <slug> stays open: <cause>`, a refused commit's cause opening `commit refused — `. Narrate a landed commit and a push that did not land as the docs phase does, with `docs` in place of `D`.
- [ ] Test against a stub wrapper and real git: each kind of ending and its register entry, the exact wrapper call, a commit refused once and then landing, one that landed although the wrapper reported an error, both ways of leaving an entry, and a second call after each.

**Verification:**

- `devscene-flow-host/tests/test_catalog_commits.py` and `test_docs_document_commits.py` pass.
- After every answer but `committed`, the entry's box is open on disk.
