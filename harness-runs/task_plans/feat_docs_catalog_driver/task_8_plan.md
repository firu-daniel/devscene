### Task 8 — Share the needs-review entries and append parity gaps

**Goal:** Give a docs catalog run what it writes to its two registers: the docs phase's choice of `needs_review.md` entries, shared instead of copied, and the gaps a writer reported, appended to `<state_dir>/docs_catalog/parity_gaps.md` under the document's own section, safely when it runs twice.

**Depends on:**

- Task 4, which adds `records/branch_artifacts.py` → `DOCS_PARITY_GAPS`.
- Task 6, which adds `host/docs_progress.py` → `UNREVIEWED_STEP`, the step of a document whose review could not be made, with the reason in the record's `cause`.

**Where this task stops.** Whether gaps are recorded at all follows `phases.parity` and is decided by Task 11, which tells the executor to keep them. Task 10 calls these functions just before the entry's commit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py`
- `devscene-flow-host/tests/test_docs_files.py`

**Source:** `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop` step 4, for the gaps; `host/docs_document_commits.py` → `DocsDocumentCommits._report_entries` and `_step_entries`, for the entries.

**Work:**

- [ ] Move `_report_entries` and `_step_entries` to `docs_files.py` as `report_entries(record, *, branch) -> list[str]` and `ending_entries(record, *, branch, state_dir) -> list[str]`, with the `NO_CAUSE` constant they use. `DocsDocumentCommits` calls them and imports the constant. `ending_entries` gives an `UNREVIEWED_STEP` record the entry it gives a `written` one, the review not made with its cause. For every step the docs phase writes, the entries stay byte for byte the same.
- [ ] Add `append_parity_gaps(repo_root, state_dir, *, slug, gaps)`. Each gap is one line, `- <gap>`, flattened with `one_line`, under the section `## <slug>`. A missing file is created, and a missing section is added at the end after one blank line.
- [ ] In a section that exists, add only the gaps it does not already hold as a whole line, after its last non-blank line. The section ends at the next `## ` line. Keep every other byte. With no gap to add, write nothing and create no file.
- [ ] Refuse a path with a symbolic link in it, and write whole through `replace_file`, as `append_needs_review` does.
- [ ] Test the entries for each step and for a record with reports against literals. Test the gaps: a new file, a new section, a section in the middle of the file, a repeated call that changes nothing, a gap with a line break, no gaps, and the refused link.

**Verification:**

- `devscene-flow-host/tests/test_docs_files.py` passes, its existing cases unchanged.
- `docs_document_commits.py` holds no copy of the moved functions or constant.
