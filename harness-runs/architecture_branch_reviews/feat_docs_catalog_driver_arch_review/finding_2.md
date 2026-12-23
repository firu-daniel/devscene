### 2. Read the docs checklist file in `records`, once

**Sites:**

- `devscene-flow-host/src/devscene_flow_host/host/next_catalog_entry.py` → `NextCatalogEntry._checklist`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_commits.py` → `CatalogCommits._checklist`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_ticks.py` → `reopen_uncommitted_ticks`, at `text = path.read_bytes().decode("utf-8")`
- `devscene-flow-host/src/devscene_flow_host/records/docs_checklist.py`, which has no function that reads the file

**Problem.** Reading a record is the `records` layer's work: *"Reading a record into a value is `records`; answering a GraphScene protocol over it, or a harness rule over it, is `host`"* (`.claude/context/devscene-flow-host.md` → `## The internal layers`). `.claude/context/conventions.md` → `### Where a new responsibility goes` adds that a responsibility with a home does not get a second one.

The branch gives the checklist a `records` module, but that module parses text only. Three `host` modules each read and decode the file themselves, and they disagree on failure:

| Reader | Missing file | Not UTF-8 |
|---|---|---|
| `NextCatalogEntry._checklist` | `RecordError`, `<path>: no such file` | `RecordError`, `<path>: not UTF-8 text` |
| `reopen_uncommitted_ticks` | returns `()` | the same `RecordError`, worded again |
| `CatalogCommits._checklist` | raw `FileNotFoundError` | raw `UnicodeDecodeError`, which names no file |

The third also departs from `.claude/context/devscene-flow-host.md` → `## Errors`, where `RecordError` is the one anticipated failure of reading a record, with a message naming the file and the cause. The sibling record already has the right shape: `records/docs_targets.py` → `docs_list_text`, which the docs phase's `host` modules import.

This is a Should Fix: `CatalogCommits` catches all three exception types, so the only visible effect is a less useful cause in the log.

**Fix.**

1. In `records/docs_checklist.py`, add `checklist_text(path: Path) -> str | None`, shaped as `docs_list_text` is: it reads bytes and decodes UTF-8, so line endings and digests are kept; returns `None` when the file is missing; and raises `RecordError(f"{path}: not UTF-8 text")` otherwise. Any other `OSError` propagates. State it in the module docstring's rule.
2. In `next_catalog_entry.py`, have `_checklist` call it and raise `RecordError(f"{self._path}: no such file")` on `None`. Both messages stay as they are.
3. In `catalog_commits.py`, have `_checklist` do the same, so a missing or undecodable checklist is a `RecordError` naming the file.
4. In `catalog_ticks.py`, have `reopen_uncommitted_ticks` call it in place of the `is_file` test and its own decode, and return `()` on `None`. Keep reading the disk text before the text at `HEAD`, and remove imports left unused.
5. In `devscene-flow-host/tests/test_docs_checklist.py`, add cases for `checklist_text`, planted under `tmp_path`: a `\r\n` text returned unchanged, a missing file as `None`, and a non-UTF-8 file as the exact `RecordError` message.
