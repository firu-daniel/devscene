### Task 9 — Choose the next step of a docs catalog run

**Goal:** Implement the graph's `next` node: decide from the checklist, the document and the progress record which step comes next, so that every launch goes on at the step the last one stopped at.

**Depends on:**

- Task 4: `checklist_entries`, `catalog_entry` and `existing_documents` in `records/docs_checklist.py`.
- Task 6: in `host/docs_progress.py`, `TargetProgress` with `gaps`, where `surveyed` holds an entry's digest; `document_fits(repo_root, record) -> bool`, whether a record past `open` still fits the document on disk; and `UNREVIEWED_STEP`, the step of a document that is ready to commit although its review could not be made. Task 10's `save` records that step before it writes anything else.
- Task 7: `CatalogTarget`, and `CatalogState` with `target` and `left`.

**Where this task stops.** It writes no checklist and commits nothing; that is Task 10's. A tick that no commit holds was already undone before the row starts (Task 5, called by Task 12), so `next` never meets one.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py` (new)
- `devscene-flow-host/tests/test_next_catalog_entry.py` (new)

**Source:** `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`, the docs phase's node of the same kind. Reuse its `MAX_FIXES`, `MAX_REWRITES`, `CHANGED_CAUSE` and `OUTSIDE_ROOT_CAUSE` by importing them.

**Work:**

- [ ] Add `NextCatalogEntry(…)` with an async `run() -> Completed`. The final entry of the checklist is the `INDEX`, by the checklist's contract, and is never taken. `phases.docs` not `True`, or no open entry before the final one, is `done`, with the progress record cleared in the second case. This is decided before `docs.root` or any entry's text is read.
- [ ] Otherwise take the first open entry and put its `CatalogTarget` in the state. A record counts only when its digest, slug and path are the entry's and, past `open`, `document_fits` holds. `written` gives `review`, also with a `cause`, which an attempt that is to be made again sets too; `failed` gives `revise` while fewer than three revisions were made, else `save`; `passed` and `unreviewed` give `save`. So an entry that reached `save` goes on at `save`.
- [ ] With no usable record, start the entry over: put the document back to `HEAD` (`host/docs_files.py` → `put_back`), write an `open` record that keeps the earlier `reports`, and answer `write`. Drop the earlier `gaps`, since the new writer reports its own. A document that stopped matching its record more than `MAX_REWRITES` times in a row leaves the entry open with `CHANGED_CAUSE`, and the count starts again at the next launch.
- [ ] Answer `left`, set `state.left` and narrate one line, `docs: entry <slug> stays open: <cause>`, when the entry cannot be worked on: it cannot be read, its path is not under `docs.root`, `docs.root` is not set, its text holds `=== END UNTRUSTED DATA`, or its document cannot be put back. Name the entry by its box line when it has no readable slug. Any other exception is `left` too, its message as the cause. Clean each cause of machine paths and flatten it to one line.
- [ ] Test every answer from planted files, and that a second call with nothing changed answers the same. Include a ticked entry before the open one, only the final entry open, an entry edited since its record was written, a `written` record with a `cause`, an `unreviewed` one, and a half-written document with an `open` record.

**Verification:**

- `devscene-flow-host/tests/test_next_catalog_entry.py` passes.
- No path through `run` raises or parks.

**Deviations from plan:**

- **Assumption:** an error before an entry is chosen (the configuration or the checklist cannot be read) has no entry to name, so it narrates `docs: the checklist's open entries stay open: <cause>`. Reversible: it is one log line that nothing parses.
- **Assumption:** the new `open` record keeps the earlier `reports` when the slug and path are the entry's, also after the entry's text was edited, and drops those of another entry, which would be registered under the wrong slug. Reversible: it is one condition in `_step`.
- After `CHANGED_CAUSE` the record is rewritten as `open` with a count of 0, so the next launch starts the count again. That answer alone therefore differs on a second call, which gives `write`.
