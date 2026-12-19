### Task 18 — Record the driver's docs phase in the developer documents

**Goal:** Record the decisions behind the driver's docs phase, and correct the developer documents that say the engine session writes the documents.

**Depends on:** Tasks 1 to 17. Check every fact against the landed code.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/config.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: after `### Phase D — the docs survey row` add `### Phase D — the docs row writes the documents`, dated 2026-12-19 (`feat_docs_phase_driver`), each decision with its reason:
  - the row keeps its graph's name, because an entry belongs to one row and a renamed file would stay behind in adopting repositories;
  - every step is chosen from the list, `HEAD` and a progress record with a digest of the document, so a stopped run neither writes a finished document again nor trusts a half-written one;
  - the revision limit is kept in that record and not in a graph counter, because a counter at its cap can only stop the run;
  - a skipped new document is deleted and a skipped update restored, because a later user-review fix run commits every changed path;
  - a refused commit is tried once more, then the target is closed for good;
  - the wrapper builds the subject from the document's first heading, because the flow host writes no subject;
  - a list with another run's section before this run's stays with the engine session.
- [ ] The same section: say which statements of the entry above it supersedes: the split between driver and engine session, the hand-off at `Dd` for a list with targets, and `needs_review.md` belonging to the engine session. The survey's own reports still go to the improvement observations. Close with a **Not yet run.** paragraph naming the suites that hold the behaviour. Leave the older dated entry's text unchanged.
- [ ] `watcher.md` → **The sequence**: the docs-survey row's sessions (`survey`, `write`, `review`, `revise`, `index`) and when the engine session still starts at `Dd`. Check the `commit-on-branch.sh` row's description of the artifact forms, and correct it if it says which of them take a path. `config.md`, the `execution.scriptDrivenPlanning` row: the docs phase whole, and the same correction on the engine session.
- [ ] `instruction-files.md` → `### The docs target list`: a change to the format also reaches `host/docs_target_edits.py` with its suite; a change to one of the four dispatch blocks under `## Loop` also reaches `host/docs_documents_dispatch.py` and the graph's `promptSource`; a change to the review loop's routes or its limit also reaches `host/docs_next_target.py` and `host/docs_document_commits.py`; the list's path is also in the `docs-document` row of `ucl_artifact`, in both copies of the library.

**Verification:**

- Every path, symbol and heading the new text names resolves in the tree.
- Outside the dated entries of `flow-graph-walker.md`, no sentence under `docs/*.md` says that the engine session continues a list the driver committed with targets of this run alone.
