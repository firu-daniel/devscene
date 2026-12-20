### Task 3 — Read the configured checks and the working copy's uncommitted changes

**Goal:** Give the flow host's `records` layer two readers: the list of configured end-of-run checks, and a fingerprint of every committable file that differs from `HEAD`.

**Where this layer stops.** These functions return values and decide nothing. Which checkout is read is the caller's choice: Task 5 passes the main checkout to the first reader and the run's working copy to the second. Running scripts is Task 4's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/config.py`
- `devscene-flow-host/src/devscene_flow_host/records/end_of_run_checks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/tests/test_end_of_run_checks.py` (new)
- `devscene-flow-host/tests/test_git_tracked.py`
- `devscene-flow-host/tests/test_config.py`

**Work:**

- [ ] `config.py`: move the part of `read_config` that reads the file, parses it and refuses a non-object into a function the new module can import. Keep every existing error message. `read_config` itself does not read `endOfRunChecks`, so a malformed list never breaks its other callers.
- [ ] `end_of_run_checks.py`: add the frozen dataclass `EndOfRunCheck(name: str, check: str, fix: str)` and `read_end_of_run_checks(repo_root: Path) -> tuple[EndOfRunCheck, ...]`, in configured order.
  - An absent key, `null` and `[]` are `()`.
  - These are each a one-line `RecordError` naming the file and the entry: a value that is not an array, an entry without string `name`, `check` and `fix`, and a `check` or `fix` that is absolute or has a `..` segment. The last one matters because the caller runs the path outside the sandbox.
  - `helpers` is not returned: only the permission profile uses it.
  - The docstring states that the shape is the schema's and that no bash reader of the entries exists.
- [ ] `git_tracked.py`: add `uncommitted_changes(repo_root: Path) -> Mapping[str, str]`, mapping each repo-relative path that differs from `HEAD` to a fingerprint of what is on disk.
  - Candidates are the paths of `git ls-tree -r -z HEAD` and of `git ls-files -z --cached --others --exclude-standard`. The second list includes `--cached` so that a new file left staged by a refused commit is seen.
  - The fingerprint is `<mode> <blob id>`, or `absent` for a path `HEAD` holds and the disk does not. Compute the blob id in Python over the raw bytes, or over the link text for a symbolic link. Use SHA-1 or SHA-256 according to the length of the ids `ls-tree` prints.
  - Skip submodules, untracked embedded repositories (a path ending in `/`), and a path neither `HEAD` nor the disk holds.
  - Decode paths with `os.fsdecode`, so a name that is not UTF-8 survives.
  - Pass `-c core.fsmonitor=false`, and use no command that can run a filter driver (`git status` and `git diff` can). This code runs outside the sandbox over a working copy whose `.git/config` a session may have edited. State that rule in the docstring.
- [ ] `test_end_of_run_checks.py`: one case per accepted shape and one per refused shape, asserting the exact message. In `test_config.py`, add one case: `read_config` still reads a configuration whose `endOfRunChecks` is malformed.
- [ ] `test_git_tracked.py`: cases for a clean tree, a modified file, a deleted file, an untracked file, a new staged file, an ignored file (left out), a changed executable bit, a symbolic link, and a file name with a space and a non-ASCII character. One more case sets a `filter` driver and `core.fsmonitor` in the repository's own configuration, each writing a marker file if it runs, and asserts that neither ran.

**Verification:**

- The three test files pass, with the existing cases of `test_config.py` unchanged: `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` are clean.
