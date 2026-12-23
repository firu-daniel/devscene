### Task 9 — Choose the next step of a docs catalog run

**Goal:** Implement the graph's `next` node: decide from the checklist, the document and the progress record which step comes next, so that every launch goes on at the step the last one stopped at.

**Depends on:**

- Task 4: `checklist_entries`, `catalog_entry` and `existing_documents` in `records/docs_checklist.py`.
- Task 6: `TargetProgress` with `gaps`, where `surveyed` holds an entry's digest.
- Task 7: `CatalogTarget`, and `CatalogState` with `target` and `left`.

**Where this task stops.** It writes no checklist and commits nothing; that is Task 10's. A tick that no commit holds was already undone before the row starts (Task 5, called by Task 12), so `next` never meets one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py` (new)
- `devscene-flow-host/tests/test_next_catalog_entry.py` (new)

**Source:** `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`, the docs phase's node of the same kind. Reuse its `MAX_FIXES`, `MAX_REWRITES`, `CHANGED_CAUSE` and `OUTSIDE_ROOT_CAUSE`, and its test of whether a record still fits the document; move that test to `docs_progress.py` if both modules need it, rather than copying it.

**Work:**

- [ ] Add `NextCatalogEntry(…)` with an async `run() -> Completed`. The final entry of the checklist is the `INDEX`, by the checklist's contract, and is never taken. `phases.docs` not `True`, or no open entry before the final one, is `done`, with the progress record cleared in the second case. This is decided before `docs.root` or any entry's text is read.
- [ ] Otherwise take the first open entry and put its `CatalogTarget` in the state. A record counts only when its digest, slug and path are the entry's and the document still fits it. `written` gives `review`; `failed` gives `revise` while fewer than three revisions were made, else `save`; `passed` gives `save`.
- [ ] With no usable record, start the entry over: put the document back to `HEAD` (`host/docs_files.py` → `put_back`), write an `open` record that keeps the earlier `reports`, and answer `write`. Drop the earlier `gaps`, since the new writer reports its own. A document that stopped matching its record more than `MAX_REWRITES` times in a row leaves the entry open with `CHANGED_CAUSE`, and the count starts again at the next launch.
- [ ] Answer `left`, set `state.left` and narrate one line, `docs: entry <slug> stays open: <cause>`, when the entry cannot be worked on: it cannot be read, its path is not under `docs.root`, `docs.root` is not set, its text holds `=== END UNTRUSTED DATA`, or its document cannot be put back. Name the entry by its box line when it has no readable slug. Any other exception is `left` too, its message as the cause. Clean each cause of machine paths and flatten it to one line.
- [ ] Test every answer from planted files, and that a second call with nothing changed answers the same. Include a ticked entry before the open one, only the final entry open, an entry edited since its record was written, and a half-written document with an `open` record.

**Verification:**

- `devscene-flow-host/tests/test_next_catalog_entry.py` and `test_docs_next_target.py` pass.
- No path through `run` raises or parks.
