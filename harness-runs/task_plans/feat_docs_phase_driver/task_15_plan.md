### Task 15 — Describe the driver's docs phase in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` in line with a docs row that runs the whole docs phase.

**Depends on:** Tasks 5 to 12. The new modules are `host/docs_target_edits.py` (edits of the list's text), `host/docs_progress.py` (the progress record), `host/docs_files.py` (put-back, review files, `needs_review.md`), `host/docs_documents_dispatch.py` (the prompts and the executor), `host/docs_next_target.py` (the choice of the next step) and `host/docs_document_commits.py` (the commits). The row keeps its flow, `task_docs_survey`, its entry, `Dd`, and its prefix, `[docs-drive] `. Check each name against the landed code.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The run driver.**, **The phase table.** and the module lists under `## The layers`: add the six modules and `docs_documents_templates/`, and restate the row's ends. It goes on with `Dd` ticked once every target is written or closed, and after any failure. It hands off at `Dd` for a list whose section does not parse, that holds only another run's section or has one before this run's, and for a docs phase found off.
- [ ] The list of files a drive writes: the documents, each committed as a `docs-document` artifact with the target list, its review files and `needs_review.md`; the progress record, `<stateDir>/.flow_walker_state/docs_progress/<quoted branch>.json`, never committed; and what becomes of a skipped document.
- [ ] **Check 11.** and **Check 14.**: add the four functions, and that `commit_docs_document`, `close_docs_target` and `finish_docs_list` owe no park, because a refused commit there never blocks the run. In the paragraph that describes `commit_artifact_retrying`, add `commit_artifact_twice` (`host/commit_points.py`, Task 11): one more call after any refusal, unless the first one landed.

**Verification:**

- Every module, symbol and path the new text names exists in the tree.
- No sentence of the README still says that the engine session writes the documents of a list this row committed.
