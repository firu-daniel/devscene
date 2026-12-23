### Task 10 — Move the existing docs drive suites to the new ending

**Goal:** The five whole-drive suites of a docs catalog run hold what they held before, now that a drive takes the `INDEX` too and ends at `next: done`.

**Depends on:** Task 9, after which a drive with every box ticked answers `(0, "consumed:\nnext: done\n", "")`, and Task 8, after which a drive with the `INDEX` open starts a writer for it.

**How.** These suites are about the other entries and the start. Give their checklists a ticked `INDEX`, planted with its committed document, so their sessions, commits and prompts stay exactly as they are. The `INDEX` itself is Tasks 11 and 12's, and the end-of-run checks are Task 13's.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py`
- `devscene-flow-host/tests/test_docs_catalog_setup_drive.py`, `devscene-flow-host/tests/test_docs_catalog_setup_interruptions.py`
- `devscene-flow-host/tests/test_docs_catalog_documents_drive.py`, `devscene-flow-host/tests/test_docs_catalog_documents_failures_drive.py`, `devscene-flow-host/tests/test_docs_catalog_documents_interruptions.py`

**Work:**

- [ ] `docs_catalog_drive_run.py`: the shared `OPEN_CHECKLIST` becomes a checklist with every box ticked, under a name that says so, and its docstring says that such a run has nothing to write. No other behaviour of the module changes here.
- [ ] The two setup suites: use that checklist, expect `next: done`, and keep every assertion on the screen, the commits and the records.
- [ ] The three documents suites: tick the `INDEX` in every planted and expected checklist, plant `docs/INDEX.md` where a case asserts on the tree, and expect `next: done`. Remove the parameter that ran a drive with the `INDEX` alone open; Task 11 covers it.
- [ ] Correct each suite's docstring where it says a drive hands the session off, leaves the final entry alone or ends with the `INDEX` open.

**Verification:**

- Each of the five edited suites passes on its own, through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `git grep -n "next: checklist" -- devscene-flow-host` prints nothing outside `devscene-flow-host/README.md`, which Task 14 edits.
- `git diff` removes no assertion about an ordinary entry's sessions, prompts, commits or log lines.

**Deviations from plan:**

- **Assumption:** the two setup suites plant no `docs/INDEX.md`, since no case there asserts on the docs tree and the shared module's behaviour was to stay as it is; reversible by passing `documents` to `DocsCatalogRun`.
- `test_docs_catalog_setup_drive.py`: the ordinary start's `an-open-entry` parameter is removed too. With the shared checklist fully ticked, it would repeat the `every-box-ticked` case.
