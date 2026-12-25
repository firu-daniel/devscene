### Task 2 — Keep a terminal run's place between two calls

**Goal:** Give a terminal run a per-branch record that outlives one call: which agents it handed out, what they have answered so far, and the few facts a headless drive holds in memory.

**Where this task stops.** It stores, reads and says whether a stored hand-out is still the current one. What a value means to the walk is Task 3's and Task 4's; which verb writes when, and the exit status of a refusal, are Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_record.py` (new)
- `devscene-flow-host/tests/test_terminal_record.py` (new)

**Work:**

- [ ] Frozen dataclasses. `StoredResult(kind, outcome, detail, failure, reason)` with `from_result` and `to_result`, which carry a GraphScene `Completed` or `Failed` there and back unchanged. `HandOut(node: str, agent: str, results: tuple[StoredResult, ...], waiting: bool)`, `waiting` being true while its agent's return is still owed. `TerminalRecord(step: str, flow: str, handed_out: tuple[HandOut, ...], row_state: Mapping[str, object], checklist: str | None, users_paths: tuple[str, ...], walk: str | None, progress: str | None)`. `step` is a new random token per hand-out, from `secrets.token_hex(4)`. `checklist` is the SHA-256 of the checklist bytes the run may commit. `users_paths` are the paths that were uncommitted when the agents went out. `walk` and `progress` are the SHA-256 of the row's saved walk file and of the docs progress file at that moment, `None` when absent.
- [ ] `TerminalRecordStore(repo_root, state_dir, branch)` with `read() -> TerminalRecord | None`, `write(record)` and `clear()`. `write` and `clear` each take `host/refusals.py` → `RefusalStore(repo_root, state_dir, branch).lock()` themselves, around the one replace or removal of the file, as `host/docs_progress.py` → `DocsProgressStore` does; `read` takes no lock. The constructor's keyword `lock_timeout`, `120.0` by default, is handed to `RefusalStore`, whose `TimeoutError` propagates. The file is `<stateDir>/.flow_walker_state/terminal_runs/<quote(branch, safe="")>.json`, its directory name a `Final`, written whole through `records/atomic_file.py` → `replace_file`, with a `version` key. A missing file and one that does not decode are both `None`: the caller then starts the run again from the files on disk.
- [ ] `TerminalRecordStore.lock()`, one exclusive `flock` on `<file>.lock`, held by a caller for its whole call. It does not wait: a lock already held is a `TerminalBusyError` whose message says that another call for this branch is still running. It keeps two calls apart and is an addition to `RefusalStore`'s lock, never a replacement. State the order in the module docstring: the call lock first, then `RefusalStore`'s for one file operation, never held around a row or around another store's `write`, since it is not re-entrant. That docstring also has *"The rule:"* and *"Deliberately not covered"*, and says that the record is an aid, never the truth: the checklist, the documents and the progress record are.
- [ ] `return_file(repo_root, state_dir, branch, node) -> Path`: `<stateDir>/scratch/flow-walker-<branch_fold>/<node>.md`, with `host/screen_calls.py` → `branch_fold`. It is ignored by git and is where the session writes what an agent returned. `forget_return(path)` removes that one file, and a missing one is no error.
- [ ] Whether a hand-out is still the current one, decided here alone. `place_digests(repo_root, state_dir, branch, flow) -> tuple[str | None, str | None]` gives the SHA-256 of the row's saved walk (`host/store.py` → `walk_state_path`) and of the docs progress file (`host/docs_progress.py` → `docs_progress_path`), `None` for an absent one; the record's `walk` and `progress` are always its answer. `refusal_of(record: TerminalRecord | None, *, step, repo_root, state_dir, branch, reentry_command) -> str | None` changes nothing and answers `None` when a `returned` call may go on, else one line with the cause: no record; `step` is not the record's token; the walk's or the progress file's digest is no longer the recorded one, which means another run went on in between; or a waiting node's return file is absent. The first three say to type `reentry_command` again, and the last names the absent file.

**Verification:**

- `test_terminal_record.py`: a round trip of a record with two hand-outs, one with an earlier `Failed("infra")` and one with a `Completed`; `None` for a missing, truncated, wrong-version and extra-key file; a branch name with a `/` staying one file; everything written staying inside `terminal_runs/`; and a second `lock()` from another open file refused while the first is held, with no wait.
- The same file: with `RefusalStore`'s lock for the branch held by another open file, `write` and `clear` on a store built with `lock_timeout=0` raise `TimeoutError` and leave the file's bytes as they were; with it free, both succeed while the call lock is held.
- The same file: `refusal_of` answers `None` for a current hand-out, and one literal line for each cause, a changed walk and a changed progress file apart; no case changes a file.
- Every planted file sits under `tmp_path`.

**Deviations from plan:**

- The plan asks that everything written stays inside `terminal_runs/`. `write` and `clear` also create `RefusalStore`'s own lock file under `round_refusals/`, as `DocsProgressStore` does, so the test admits that one file and no other.
- **Assumption:** `terminal_record.py` also exports `new_step()`, which makes the `step` token for Task 3's `hold`; reversible, since nothing calls it yet.
- **Assumption:** with several return files absent, `refusal_of` names the first in hand-out order; reversible, since only the wording of one line depends on it.
