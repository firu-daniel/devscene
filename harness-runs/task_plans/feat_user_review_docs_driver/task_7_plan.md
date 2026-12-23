### Task 7 — Name what an unfinished docs step leaves modified, and put it back

**Goal:** One module, `host/open_docs_step.py`, that says which files an unfinished docs step of a user-review round may have left modified, and returns them to `HEAD`.

**Where this task stops.** Nothing calls it yet. Task 8 calls `put_back_docs_step` before the entry is ticked, so a finished step leaves nothing modified. Task 13 hands `unfinished_docs_paths` to the round's working tree check, which parks a launch on any other modified tracked file.

The two decisions it carries: the check does not park on a document, a target list or a docs record that an unfinished docs step left modified, and the accepted cost is that a person's uncommitted edit of those files made at that point cannot be told from the step's own.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_docs_step.py` (new)
- `devscene-flow-host/tests/test_open_docs_step.py` (new)

**Work:**

- [ ] `unfinished_docs_paths(repo_root: Path, state_dir: str, branch: str) -> tuple[str, ...]`: `()` unless the ledger `HEAD` holds has `USER_REVIEW_RUN_GATES_ENTRY` resolved and `REVIEW_DOCS_ENTRY` open; a mark on disk decides nothing, and a `HEAD` with no ledger is `()`. Otherwise, in this order, repo-relative: the branch's target list (`DOCS_TARGETS`), `DOCS_NEEDS_REVIEW`, `DOCS_REVIEWS` ending in `/`, then the documents. A `RecordError` propagates. Follow `host/open_round_summary.py` for shape and docstring.
- [ ] The documents are the folder `read_config(repo_root).docs_root` names, ending in `/`, and nothing when it is unset. When it names the repository root (`.` once normalised), a folder would cover every file of the repository and hide a code edit, so the documents are instead `INDEX.md` and the path of every target in the list on disk and the list at `HEAD`, whatever its section and mark, `none` left out. A list that is missing or does not parse adds nothing.
- [ ] `put_back_docs_step(repo_root, state_dir, branch, *, keep: Sequence[str] = ()) -> DocsPutBack`, a frozen dataclass of `paths: tuple[str, ...]`, what was returned, and `failures: tuple[str, ...]`, one line per path that was not, naming it and the cause. It takes every path of `records/git_tracked.py` → `modified_tracked_files` that is one of `unfinished_docs_paths` or under one ending in `/`, less `keep`. A path `HEAD` holds goes through `host/docs_files.py` → `put_back`. A staged file `HEAD` does not hold is only unstaged (`docs_files.unstage`) and stays on disk, so no new document is deleted. A failure on one path never stops the others. Outside the window it does nothing. An error of the listing itself propagates.
- [ ] `test_open_docs_step.py`, over repositories planted under `tmp_path`: each ledger state for the window, `[-]` on `RG` and on `R5d` included; the paths with a docs root, with none and with `.`; an untracked file never touched; a modified and a deleted document, a modified list, register and review file each back to `HEAD`'s bytes and unstaged; a staged new document unstaged and still on disk; a file outside the paths untouched; `keep` respected; a document turned into a symbolic link reported as a failure while the next path is still returned.

**Verification:**

- `tests/test_open_docs_step.py` passes, its expected values literals written from the rules above.
- After `put_back_docs_step` with no failure and no `keep`, `modified_tracked_files` names nothing under the step's paths.
