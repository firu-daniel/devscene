### Task 8 — Append to the parity gaps register

**Goal:** Add the gaps a writer reported to `<state_dir>/docs_catalog/parity_gaps.md`, under the document's own section, safely when it runs twice.

**Depends on:** Task 4, which adds `records/branch_artifacts.py` → `DOCS_PARITY_GAPS`.

**Where this task stops.** Whether gaps are recorded at all follows `phases.parity` and is decided by Task 11, which tells the executor to keep them. Task 10 calls this function just before the entry's commit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py`
- `devscene-flow-host/tests/test_docs_files.py`

**Source:** `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Per-entry loop` step 4.

**Work:**

- [ ] Add `append_parity_gaps(repo_root, state_dir, *, slug, gaps)`. Each gap is one line, `- <gap>`, flattened with `one_line`, under the section `## <slug>`. A missing file is created, and a missing section is added at the end after one blank line.
- [ ] In a section that exists, add only the gaps it does not already hold as a whole line, after its last non-blank line. The section ends at the next `## ` line. Keep every other byte. With no gap to add, write nothing and create no file.
- [ ] Refuse a path with a symbolic link in it, and write whole through `replace_file`, as `append_needs_review` does.
- [ ] Test a new file, a new section, a section in the middle of the file, a repeated call that changes nothing, a gap with a line break, no gaps, and the refused link.

**Verification:**

- `devscene-flow-host/tests/test_docs_files.py` passes, its existing cases unchanged.
