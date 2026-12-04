### Task 4 — Add the screened-line ledger writer, the modified-tracked reader and `--path` on `commit_artifact`

**Goal:** Give the screen's two committing nodes the effects they need. One effect writes a `SAFE` pair into the ledger's screening record. One reads which screened paths are modified tracked files. One lets `commit_artifact` pass `--path` to the wrapper, so that the re-screened edit commit (`--artifact rescreened-input --path … --push`) can be spelled.

**Where this layer stops.** These are single effects with no routing. When they run, and which outcome a result becomes, is **Task 5**'s (`host/screen_functions.py` → `record_screened` for the ledger write, `commit_screened` for its commit, `commit_rescreened`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`: `commit_artifact` gains `paths`
- `devscene-flow-host/tests/test_commit_points.py`: its `--path` cases
- `devscene-flow-host/src/devscene_flow_host/records/worktree_status.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/screen_record.py` (new)
- `devscene-flow-host/tests/test_worktree_status.py` (new) and `devscene-flow-host/tests/test_screen_record.py` (new)

**Work:**

- [ ] **`commit_points.py`.** `commit_artifact` gains the keyword `paths: Sequence[str] = ()`. For each path, in order, it appends `--path <p>` after the `--entry` / `--flip` arguments and before `--push`. The docstring's call spelling gains `[--path <p>]…`. Every existing call is unchanged. `test_commit_points.py` adds:
  - a case asserting the argv a planted fake wrapper records for `paths=("a", "b"), push=True`, which is `--artifact rescreened-input --path a --path b --push`;
  - a case asserting that no `--path` appears when `paths` is empty.
- [ ] **`records/worktree_status.py`.** `modified_tracked_paths(repo_root: Path, paths: Sequence[str]) -> tuple[str, ...]`.
  - It runs one bare `git status --porcelain -- <path>…` in `repo_root`, with a fixed argument vector and no shell, isolated as `records/worktree_branch.py` runs `git`.
  - It returns, in the order given, each path whose status line does **not** begin `??`. That is the modified tracked file, read as `plugin/instructions/prompt_injection_screen.md` step 4's `git status --short` reads it.
  - An empty `paths` runs nothing and returns `()`.
  - A `git` failure is a `RecordError` with a one-line message naming the command and its cause.
  - The docstring names step 4 as the reader it reads as, and says it decides nothing.
- [ ] **`host/screen_record.py`.** The docstring opens with *"The rule:"*.
  - `SCREEN_ENTRIES: Final` maps engine to its ledger entry and section:
    - `"task"` → `("P0", "P0. Untrusted input screened (prompt-injection-reviewer SAFE)", "## Planning")`;
    - `"user_review"` → `("R0", "R0. Untrusted input screened (prompt-injection-reviewer SAFE)", "## Fix planning")`;
    - the docs engine has no row, because it records nothing (`prompt_injection_screen.md` step 5).

    The entry texts are copied byte-for-byte from `autonomous_pause_and_ledger.md` → `### 1.3 Templates`.
  - `SCREENED_LINE = "  - screened: {path} sha256={sha}"` is the §1.3 record line, which is a wire `plan` reads back.
  - `append_screened_line(repo_root, state_dir, branch, engine, *, path, sha) -> bool`:
    - It checks before it acts: when the exact line already sits under the entry, it returns `False` and leaves the file untouched.
    - Otherwise it inserts the line after the entry line and that entry's existing record lines.
    - On a ledger with no entry line, it first inserts `- [x] <entry text>` as the first line after the section heading (§1.4's later-launch flip).
    - It returns `True`.
    - The file is replaced atomically, through a temporary file in its own directory and `os.replace`, with mode `0o644`, as `commit_points.flip_ledger_entry` does.
    - A missing ledger, or a missing section heading, is a `RecordError`.
    - An engine with no `SCREEN_ENTRIES` row returns `False` and writes nothing.
- [ ] **Tests.** Each file's header opens *"The rule this file exists to enforce"*, and every expected value is a literal.
  - `test_worktree_status.py` plants a git repository under `tmp_path` (`round_fixtures.git`). It asserts that a modified tracked file is returned, that an untracked one and an unchanged one are not, that empty `paths` gives `()`, and that a non-repository raises `RecordError`.
  - `test_screen_record.py` plants a ledger from the §1.3 template. It asserts:
    - the line lands under `P0` after any earlier record line;
    - a second call returns `False` with the bytes unchanged;
    - a ledger with no `P0` gains `- [x] P0. …` first;
    - a missing ledger is a `RecordError`;
    - engine `docs` writes nothing.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_worktree_status.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_record.py` passes.
- `grep -n "screened: " devscene-flow-host/src/devscene_flow_host/host/screen_record.py` shows the §1.3 form exactly once.
