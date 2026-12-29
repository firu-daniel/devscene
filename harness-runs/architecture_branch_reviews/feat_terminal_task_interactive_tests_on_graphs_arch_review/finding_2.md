### 2. Write the leave-out list in one place

**Site:** `devscene-flow-host/src/devscene_flow_host/host/test_round_functions.py` → `TestRoundFunctions._leave_out`, *`replace_file(path, b"".join(os.fsencode(rel) + b"\0" for rel in left))`*, and `_LEAVE_OUT_SUFFIX`.

**Problem.** The list of paths a commit leaves out is a wire: the commit wrapper reads it through `--leave-out` as NUL-separated repo-relative paths. The flow host already writes it in `host/task_files.py` → `TaskFiles.leave_out_file`, with its own `_LEAVE_OUT_SUFFIX` of the same value. The branch adds a second writer: the same suffix, the same byte encoding, the same whole-file write and the same return of a repo-relative path. A change to the format the wrapper reads would have to find both.

**Rules.** `.claude/context/conventions.md` → `### Where a new responsibility goes`: *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*. `.claude/context/devscene-flow-host.md` → `## Shared code and constants` makes a record's fixed names one module's constants, imported from there.

This is a Should Fix: both writers produce the same bytes today.

**Fix.**

- [ ] In `host/commit_points.py`, which already owns the `--leave-out` argument and states the list's format in its docstring, add a public `LEAVE_OUT_SUFFIX: Final = ".leave-out"` and a function `write_leave_out(repo_root: Path, path: Path, rels: Sequence[str]) -> str`. It writes `rels` NUL-terminated through `records/atomic_file.py` → `replace_file` and returns `path` repo-relative in POSIX form. It takes no lock; its docstring entry says that the caller holds `RefusalStore`'s.
- [ ] In `host/task_files.py`, delete `_LEAVE_OUT_SUFFIX`, and have `leave_out_file` build its path with `LEAVE_OUT_SUFFIX` and call `write_leave_out` under its lock.
- [ ] In `host/test_round_functions.py`, do the same in `_leave_out`, and drop `_LEAVE_OUT_SUFFIX` and the `os` import if nothing else uses it. Which paths are left out stays decided there.
- [ ] In `devscene-flow-host/tests/test_commit_points.py`, add one case for `write_leave_out`: two paths, one with a non-ASCII name, asserting the literal bytes and the returned path.

**Verification:** `bash scripts/typecheck.sh` passes, and the new case passes in `devscene-flow-host/tests/test_commit_points.py`.
