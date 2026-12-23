### Task 6 — Recognise the checklist's INDEX entry and read the names its prompt needs

**Goal:** The host has one place that says whether a checklist entry is the `INDEX` and which document the index is, and `read_config` answers the project's name and the reference implementation's.

**Where this task stops.** Nothing calls the new module yet. Task 7 builds the prompts, and Task 8 takes and commits the entry.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/tests/test_config.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_index.py` (new)
- `devscene-flow-host/tests/test_catalog_index.py` (new)

**Work:**

- [ ] `config.py`: `HarnessConfig` gains `project_name: str | None = None`, from `projectName`, and `reference_name: str | None = None`, from `parity.referenceName`. Each is `None` when absent, empty, not a string, or under a `parity` that is not an object, and never a `RecordError`, as `docs_root` is read. Name `hr_project_name` as `projectName`'s bash reader, state that `parity.referenceName` has none, and correct the docstring's count of keys.
- [ ] `catalog_index.py`, with a docstring rule, holding:
  - `INDEX_SLUG: Final = "index"`, the folder and register name the index's records use whatever the entry's own slug is.
  - `index_path(docs_root: str) -> str`: `INDEX.md` under `docs_root`, repo-relative, joined as a `PurePosixPath`, so a `docs_root` of `.` gives `INDEX.md`. The file name is imported from `host/docs_target_list.py` → `INDEX_FILENAME`.
  - `index_title(project_name: str | None, main_repo: Path) -> str`: `<project> Docs Index` on one line, the project being the main checkout's directory name when `project_name` is `None`, as `hr_project_name` falls back. Never the run copy's directory name, which carries the branch.
  - `is_index(entry: ChecklistEntry, docs_root: str) -> bool`.
- [ ] `is_index`, the rule: an entry whose box line has a path (`entry.key` of two parts) is the `INDEX` exactly when that path, as a `PurePosixPath`, equals `index_path(docs_root)`. Its slug, type and title are not read, so `INDEX` and `index` are both accepted, and a feature document whose slug is `index` is not. An entry whose box line names no path is the `INDEX` only when that line, less backticks and blanks, is `index` in any letter case.
- [ ] `test_config.py`: each key read; absent, empty and non-string values are `None`; a `parity` that is a list is `None`.
- [ ] `test_catalog_index.py`: `` `INDEX` · concept · docs/INDEX.md ``, `` `index` · … · ./docs/INDEX.md `` and a bare `` `INDEX` `` line are the index. `` `index` · feature · docs/features/index.md ``, `` `INDEX` · concept · docs/README.md `` and a malformed line naming another document are not. Cover a `docs_root` of `.` and both title sources.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_catalog_index.py` and the same command for `tests/test_config.py` pass.
- Lint and typecheck of the package pass.
- Entries in the tests come from `checklist_entries` over literal text, never from hand-built `ChecklistEntry` values.
