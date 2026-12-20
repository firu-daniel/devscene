### 2. Give git's file modes one owner in the flow host

**Site:**

- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` → `_on_disk`, the inline literals in `mode, data = "120000", os.fsencode(os.readlink(path))` and `mode = "100755" if status.st_mode & stat.S_IXUSR else "100644"`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` → `_EXECUTABLE_MODE: Final = "100755"` and `_LINK_MODE: Final = "120000"`
- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `_EXECUTABLE_MODE: Final = "100755"` and `_FILE_MODES: Final = ("100644", _EXECUTABLE_MODE)`, which were there before this branch

**Problem.** `git_tracked.py` now returns git's file modes to its callers, in `CommittedFile.mode` and in the fingerprints of `uncommitted_changes`. It writes the mode values as inline literals, and `end_of_run_step.py`, which reads `CommittedFile.mode`, keeps its own private copies of two of them. `docs_files.py` already held a third copy of `100755`. The module that produces the value does not own its names.

**Rule.** `.claude/context/devscene-flow-host.md` → `## Shared code and constants`: a record's in-record literals "are module-level `Final` constants in the module that reads or writes them, and other modules import them from there". `.claude/context/conventions.md` → `### Where a new responsibility goes`: "Before adding a copy of anything, grep for it", and import the owner instead.

**Why Should Fix.** All the copies hold the same correct values, so nothing behaves wrongly.

**Fix.**

- [ ] In `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, add three public module-level `Final` constants beside `ABSENT`: `REGULAR_MODE` (`"100644"`), `EXECUTABLE_MODE` (`"100755"`) and `LINK_MODE` (`"120000"`). Use them in `_on_disk`.
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`, delete `_EXECUTABLE_MODE` and `_LINK_MODE`, import `EXECUTABLE_MODE` and `LINK_MODE` from `devscene_flow_host.records.git_tracked`, and use them in `_restore`.
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/docs_files.py`, delete `_EXECUTABLE_MODE`, import `REGULAR_MODE` and `EXECUTABLE_MODE` from the same module, and build `_FILE_MODES` from them.

Leave the two `_restore` functions separate. They treat a symbolic link differently on purpose: `docs_files.py` refuses one, and `end_of_run_step.py` replaces it. Keep the tests' expected modes as literals: the testing bar asks for values stated literally.
