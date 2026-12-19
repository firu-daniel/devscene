### 2. A skipped document written under another name stays on disk and lands in a later commit

**Site:** `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` → `DocsDocumentsExecutor._check_doc_path`, "if PurePosixPath(named) not in accepted:"

**Class:** Wrong behaviour
**Failure:** If `docs-writer` writes the target `docs/guide.md` to `docs/guides.md` and reports that path, then the target is closed as skipped while `docs/guides.md` stays untracked, and the next user-review fix commit, which stages every changed path, contains the skipped document.

**Problem.** A `doc_path` other than the target's is refused, and after three attempts `close` puts back `target.path` alone. The file the writer named is never touched. The task prompt requires that "The content of a skipped document never lands in a later commit". An existing document edited by mistake keeps that edit in the same way.

**Executed.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/docs_probe.py stray` drove such a writer. The target was closed with "the answer names 'docs/guides.md', not 'docs/guide.md'", `git status` still listed `?? docs/guides.md`, and a following commit of every changed path contained it.

**Fix.** Put back the file a refused answer names, when it is a document of the docs tree.

1. Use `in_docs_root(rel, docs_root)` of `host/docs_files.py`, which Finding 3 adds. If it is not there yet, add it as that finding states.
2. In `DocsDocumentsExecutor`, add a method called from `_check_doc_path` just before its last `raise`:
   - take `named` relative to the run copy: as it is when relative, else less `self._repo_root` or `self._repo_root.resolve()`; return when it is absolute and under neither;
   - read `docs_root` with `read_config(self._repo_root)`; return when it is `None` or `in_docs_root` is false;
   - call `put_back(self._repo_root, rel)`.

   Catch `Exception` around the whole method and narrate one line, `D: docs {node} of {slug}: '{path}' was not put back: {cause}`, its path and cause through `_clean`. The refusal stays `Failed("infra")` with its present text. Pass the node's name to `_check_doc_path` for that line.

   `put_back` already refuses a symbolic link, restores a tracked file to `HEAD` and deletes only an untracked file git does not ignore. No other document is uncommitted at this point, since each target is committed or closed before the next.
3. Add the rule to the module docstring. Under "Deliberately not covered" add: a file written elsewhere that the answer does not name.
4. Tests, under `devscene-flow-host/tests/`:
   - `test_docs_documents_dispatch.py`: make `_Run.copy` a git repository with a `devscene.config.json` whose `docs.root` is `docs`. Add cases for a named new file deleted, a named committed file restored, and a named file outside `docs` left alone, each with the refusal's text unchanged.
   - `test_docs_documents_failures_drive.py`: add the probe's drive, a writer that writes and names `docs/guides.md` three times. `uncommitted_docs()` is empty, `docs/guides.md` is in no commit, and the second target is written.

**Verification:** both test files pass through the single-file command, and the type check is clean.
