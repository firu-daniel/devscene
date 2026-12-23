### Task 8 — Take, commit and leave the INDEX as the checklist's last entry

**Goal:** The documents row works through the whole checklist: once every other entry is ticked it takes the final one, only if that is the `INDEX`, and commits it as every other entry is committed. The row answers `handed_off` only when no entry is open.

**Depends on:** Task 6 — `host/docs_target_edits.py` → `INDEX_SLUG` and `index_path(docs_root)`, which returns a `PurePosixPath`; `host/catalog_index.py` → `index_title(project_name, main_repo)` and `is_index(entry, docs_root)`; and `HarnessConfig.project_name`. Task 7 — `CatalogTarget.index`, and the prompts for a target that sets it.

**Where this task stops.** What the drive answers after the row is Task 9's. The whole-drive suites are Tasks 10 to 13's: they still expect the old ending until Task 10 lands.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py`
- `devscene-flow-host/tests/test_next_catalog_entry.py`
- `devscene-flow-host/tests/test_catalog_commits.py`
- `devscene-flow-host/tests/test_catalog_run.py`

**Work:**

- [ ] `NextCatalogEntry._next`: take the first open entry of all of them, so the final one is reached only when every other is ticked. No open entry is `DONE_OUTCOME` and clears the record, whatever the final entry is.
  - The final entry that is not the `INDEX` is `LEFT_OUTCOME` through the existing `STAYS_OPEN_LINE`, with a cause saying that the checklist's final entry must be the INDEX and naming `index_path(docs_root)`. Nothing is written or put back for it, and no record is stored. No `docs.root` is `NO_ROOT_CAUSE`, asked first.
  - The `INDEX` becomes a `CatalogTarget` with `index=True`, slug `INDEX_SLUG` (the folder and register name of the index's records, whatever the entry's own slug is), path `str(index_path(docs_root))`, type `concept`, the title of `index_title`, an empty entry, and the entry's digest and line. Its own text is not parsed, so a missing title or entry blob refuses nothing. `_step` then runs unchanged: the record, the three revisions, the rewrites and the put-back are every entry's.
- [ ] `NextCatalogEntry._next` with `phases.docs` not `True`: with an open entry, answer `LEFT_OUTCOME` through `CHECKLIST_STAYS_OPEN_LINE` with the cause `phases.docs is not true`, writing nothing and keeping the record; with none, `DONE_OUTCOME`, the record kept as today. Before this, `done` with an open entry led to an engine session, which no longer starts.
- [ ] `CatalogCommits._held`: also accept the final entry, when `is_index` holds, every other entry is ticked, the record's slug and path are the index's, and the digest matches as for any entry. Any other final entry stays `RECHECK_OUTCOME`. `save`'s paths, tick, commit, refusal and cleanup, and `leave`, need no change: they work from the record's slug and path. Correct both modules' docstrings.
- [ ] `test_next_catalog_entry.py` and `test_catalog_commits.py`: the index is not taken while another entry is open, ahead of it or malformed; it goes on at each recorded step; a final entry that is another document stays open with its exact line and an untouched tree; the docs phase off with and without an open entry; the index saved in one commit with its tick, review folder and registers; saved with another entry reopened is `recheck`; a commit refused twice leaves the box open and the document and record in place; `leave` puts an index that `HEAD` holds back to its bytes. Replace the cases that said the final entry is never taken.
- [ ] `test_catalog_run.py`: a checklist with the `INDEX` alone open runs a writer and a reviewer and hands off with every box ticked; a blocked index writer is `unfinished`; parity gaps the index's writer reports are kept with the phase on alone.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_next_catalog_entry.py`, and the same command for `tests/test_catalog_commits.py` and `tests/test_catalog_run.py`, pass.
- No path of `_next` returns `DONE_OUTCOME` while an entry is open.
- `host/catalog_ticks.py` is unchanged: a tick of the `INDEX` that no commit holds is opened by the rule every entry has.
- Lint and typecheck of the package pass.
