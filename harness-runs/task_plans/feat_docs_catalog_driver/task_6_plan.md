### Task 6 — Let the documents executor serve a catalog run

**Goal:** Make the docs phase's executor and progress record usable by a docs catalog run, with no change to what a task run or a user-review round does.

**Where this task stops.** The catalog's prompts are Task 7's; choosing an entry and writing its first record are Task 9's; the registers' entries are Task 8's. Nothing here writes a record at the new step: Task 10's `save` does.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_progress.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`
- `devscene-flow-host/tests/test_docs_progress.py`
- `devscene-flow-host/tests/test_docs_documents_dispatch.py`

**Work:**

- [ ] In `docs_progress.py`, add `gaps: tuple[str, ...] = ()` to `TargetProgress`: the parity gaps the writer reported, kept until the document is committed. Add the step `UNREVIEWED_STEP = "unreviewed"`: the document's review could not be made, `cause` says why, and it is ready to commit. Only a docs catalog run writes it, since `written` also describes a review that was cut short and must be made again. Raise the record's version, so an older file reads as `None`, which already costs at most one document written again. State in the docstring that for a docs catalog entry `surveyed` holds the entry's digest, so an entry whose text was edited is a new one. `docs_next_target.py` carries `gaps` over wherever it carries `reports`.
- [ ] Move the test of whether a record past `open` still fits its document to `docs_progress.py` as `document_fits(repo_root, record) -> bool`: the file is there, and at `failed` it was not taken back to `HEAD` (`taken_back`), at any other step it has the record's digest. `NextDocsTarget._usable_record` and `DocsDocumentCommits._still_there` call it in place of their own copies. Each keeps the rest of its behaviour: the first returns an `open` or `refused` record without asking, the second accepts only `written`, `failed` and `passed` and reads a `RecordError` or an `OSError` as no.
- [ ] Have `DocsDocumentsExecutor` need only a target's `slug` and `path`: type its `state` as a read-only protocol that `DocsDocumentsState` satisfies unchanged.
- [ ] Give the executor `phase: str = "D"`, which opens `TARGET_LINE`, `NOTE_LINE`, `FAILED_LINE` and `NOT_PUT_BACK_LINE` in place of the fixed `D`. With the default, every line is byte for byte today's. Give it `keep_gaps: bool = False` too. When true, the `parity_gaps` of a `written` answer, cleaned as `notes` are, are added to the record's `gaps`, each once and in order, on a first writing and on a revision alike.
- [ ] Test the new field's and the new step's round trip and an old version read as `None`; `document_fits` at each step past `open`, with the document unchanged, changed, missing and taken back to `HEAD`; the lines under another `phase`; gaps kept across a revision; and gaps ignored by default.

**Verification:**

- `test_docs_progress.py` and `test_docs_documents_dispatch.py` pass. No expected log line of an existing case changes, and an expected record changes only by the new field and the version.
- `test_docs_next_target.py`, `test_docs_document_commits.py` and `test_docs_documents_drive.py` are not edited, except where one spells a whole stored record.
