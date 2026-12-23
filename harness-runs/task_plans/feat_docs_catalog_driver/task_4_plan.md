### Task 4 — Read the docs checklist and its entries

**Goal:** Read a docs catalog run's checklist into plain values: which entries it has, which are open, and what each one tells the writer.

**Where this task stops.** This module reads values and decides nothing: which entry comes next is Task 9's, and editing a box is Task 5's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/docs_checklist.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py`
- `devscene-flow-host/tests/test_docs_checklist.py` (new)

**Source:** `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Checklist entry format (parse contract)`.

**Work:**

- [ ] Move `DOCS_CHECKLIST` to `branch_artifacts.py`, since several modules now use it, and add `DOCS_PARITY_GAPS`, `{state_dir}/docs_catalog/parity_gaps.md`. `setup_functions.py` imports `DOCS_CHECKLIST` under the same name.
- [ ] Add `checklist_entries(text) -> tuple[ChecklistEntry, ...]`. `ChecklistEntry` is frozen: `line` (the box line's index), `ticked`, `text` (the whole block), `digest`, the SHA-256 of `text` with its box read as open, so a tick does not change it, and `key: tuple[str, ...]`, which an edit to the title, the type or the `entry:` text does not change: `(slug, path)` when the box line reads `` `<slug>` · <type> · <path> `` with any type, else the box line without its box as the only item. A line opens an entry when its first non-blank characters are `- [ ] ` or `- [x] `, exactly as `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_ledger_state` reads it; the block runs to the next such line or the end. This function never refuses an entry.
- [ ] Add `catalog_entry(entry, path) -> CatalogEntry`, frozen: `slug`, `doc_type`, `output_path`, `title` and `entry`, the raw text after `entry:` to the end of the block, inner line breaks kept. A box line that is not `` `<slug>` · <type> · <path> ``, a type other than `feature` or `concept`, and a missing or empty title or entry are each a `RecordError` with a one-line message naming the file and the cause.
- [ ] Add `existing_documents(entry, docs_root) -> tuple[str, ...]`, repo-relative. It reads the blob's `existing:` token up to the next ` ; ` or the end, drops a closing `(…)` note, and splits on ` + `. A bare file name after the first is taken in the folder of the path before it. An absolute path or one with a `..` segment is a `RecordError`; no token is `()`.
- [ ] Test each rule against literals, among them: indented boxes, a CRLF file, an entry blob over several lines, the `key` of an edited entry and of a malformed box line, each refusal's exact message, and the instruction file's two `existing:` examples with its bare-file-name example.

**Verification:**

- `devscene-flow-host/tests/test_docs_checklist.py` passes.
- `setup_functions.py` imports `DOCS_CHECKLIST` from `records/branch_artifacts.py` and defines no copy.
- An entry that `catalog_entry` refuses is still returned by `checklist_entries`, so one malformed entry does not hide the others.
