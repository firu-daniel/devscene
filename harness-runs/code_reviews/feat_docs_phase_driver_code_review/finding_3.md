### 3. Closing a target outside the docs root deletes or reverts that file

**Site:**
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` → `DocsDocumentCommits.close`, "lambda: put_back(self._repo_root, target.path)"
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` → `_start`, "if \"..\" in path.parts or PurePosixPath(docs_root) not in path.parents:"

**Class:** Wrong behaviour
**Failure:** If `NextDocsTarget` refuses a target whose path is not under `docs.root`, then `close` runs `put_back` on that path and deletes the file when it is untracked, or reverts its uncommitted changes when it is tracked.

**Problem.** `_start` refuses such a target before anything is written, to leave the file alone. The refusal's outcome is `close`, which puts back every target's path without the same check. No document was written there, so there is nothing to put back, and the file is not the docs phase's. The driver's own survey refuses such a path, but a list an engine session wrote has no such check, and the driver continues those lists. `test_docs_next_target.py` → `test_a_path_outside_the_docs_root_is_closed_untouched` covers `next` alone.

**Executed.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/docs_probe.py outside` drove a committed list with the open target `src/notes.txt` and an untracked file at that path. The target was skipped with "its path is not under 'docs'", and the file no longer existed after the drive.

**Fix.**

1. In `host/docs_files.py`, add and name in the module docstring:
   ```python
   def in_docs_root(rel: str, docs_root: str) -> bool:
       path = PurePosixPath(rel)
       return ".." not in path.parts and PurePosixPath(docs_root) in path.parents
   ```
   Use it in `docs_next_target.py` → `_start` in place of the inline condition.
2. In `docs_document_commits.py`, add a method that `close` gives to `_attempt` in place of the lambda. It reads `docs_root` with `read_config(self._repo_root)`, raises `RecordError("docs.root is not set")` when it is `None`, returns when `in_docs_root(target.path, docs_root)` is false, and otherwise calls `put_back`.
3. In that module's docstring, change "Otherwise it puts the document back" to "Otherwise it puts the document back when its path is under `docs.root`".
4. Tests, under `devscene-flow-host/tests/`:
   - `test_docs_document_commits.py`: close a `refused` record for an untracked `src/a.py` and for a tracked `src/a.py` with an uncommitted change. Both keep their bytes, and the entry is `[-]` with the record's cause.
   - `test_docs_files.py`: `in_docs_root` for a path under the root, the root itself, a sibling with the same prefix, a `..` path and an absolute path.

**Verification:** both test files and `tests/test_docs_next_target.py`, whose import this fix may move, pass through the single-file command if edited, and the type check is clean.
