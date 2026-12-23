### Task 13 — Prove the documents through whole drives

**Goal:** Show with whole `devscene-run-driver --engine docs` drives and stubbed agents that the open entries are written, reviewed, revised and committed as the task prompt asks.

**Depends on:** Task 12, after which such a drive screens the checklist, works through every open entry but the final one, and answers `consumed:` then `next: checklist` with status `0`.

**Where this task stops.** Entries left open are Task 14's cases; interruptions and resumes are Task 15's. Both build on the support module this task extends.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_documents_drive.py` (new)

**Work:**

- [ ] Extend `DocsCatalogRun`: a script for the `docs-writer` and one for the `docs-reviewer` beside the screen's; `docs.root` and a `phases.parity` switch in the configuration; and the `docs-catalog-document` kind in the stub wrapper, which commits the document, the checklist and the records that exist, and logs each call. A drive still fails its case on any other agent or commit. For a run that scripts no writer and no reviewer, the existing constructor, `drive` and `killed_drive` keep their names, defaults and behaviour, since the start's suites use them. Reuse the session builders of `docs_drive_run.py` where they fit.
- [ ] Cover the ordinary run: two open entries between ticked ones are written in checklist order, one commit each, ticked entries and their documents untouched, then one hand-off. With only the `INDEX` open, and with nothing open, no writer starts and the drive hands off.
- [ ] Compare whole prompts with literals for the writer, the reviewer and the revising writer, for a plain entry, a refresh and a merge.
- [ ] Cover the reviews: a failure then a pass; four failures, which commit the document as it is with one register line; and a reviewer that returns a blocker, one that fails on every attempt, and one that answers `phase_disabled`, each committed as it is with one register line.
- [ ] Cover the registers: gaps recorded with parity on and nothing written with it off; an instruction reported by the writer and one reported by the reviewer. In every case each commit holds exactly the document, the checklist and the records changed for that entry, and no ledger or observations file exists.

**Verification:**

- `test_docs_catalog_documents_drive.py` passes.
- For every commit a drive makes, a check in the support module finds each box ticked in it to have its document in the same tree.

**Deviations from plan:**

- **Assumption:** "each box ticked in it" is read as each box the commit ticks against its parent, because `OPEN_CHECKLIST` holds ticked entries whose documents the start's suites never plant. Reversible: it is one set difference in `docs_catalog_drive_run.py` → `assert_ticks_have_documents`.
- The start's two suites, `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py`, use the changed support module but were not run, since this task does not edit them: deferred to the Run gates phase. That they keep passing rests on reading: their names, defaults and `Drive` equality are unchanged.
