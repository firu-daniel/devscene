### Task 6 — Let the documents executor serve a catalog run

**Goal:** Make the docs phase's executor and progress record usable by a docs catalog run, with no change to what a task run or a user-review round does.

**Where this task stops.** The catalog's prompts are Task 7's; choosing an entry and writing its first record are Task 9's; the parity gaps register is Task 8's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_progress.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py`
- `devscene-flow-host/tests/test_docs_progress.py`
- `devscene-flow-host/tests/test_docs_documents_dispatch.py`

**Work:**

- [ ] Add `gaps: tuple[str, ...] = ()` to `TargetProgress`: the parity gaps the writer reported, kept until the document is committed. Raise the record's version, so an older file reads as `None`, which already costs at most one document written again. State in the docstring that for a docs catalog entry `surveyed` holds the entry's digest, so an entry whose text was edited is a new one. `docs_next_target.py` carries `gaps` over wherever it carries `reports`.
- [ ] Have `DocsDocumentsExecutor` need only a target's `slug` and `path`: type its `state` as a read-only protocol that `DocsDocumentsState` satisfies unchanged.
- [ ] Give the executor `phase: str = "D"`, which opens `TARGET_LINE`, `NOTE_LINE`, `FAILED_LINE` and `NOT_PUT_BACK_LINE` in place of the fixed `D`. With the default, every line is byte for byte today's.
- [ ] Give it `keep_gaps: bool = False`. When true, the `parity_gaps` of a `written` answer, cleaned as `notes` are, are added to the record's `gaps`, each once and in order, on a first writing and on a revision alike.
- [ ] Test the new field's round trip and an old version read as `None`; the lines under another `phase`; gaps kept across a revision; and gaps ignored by default.

**Verification:**

- `test_docs_progress.py` and `test_docs_documents_dispatch.py` pass. No expected log line of an existing case changes, and an expected record changes only by the new field and the version.
- `test_docs_next_target.py`, `test_docs_document_commits.py` and `test_docs_documents_drive.py` are not edited, except where one spells a whole stored record.
