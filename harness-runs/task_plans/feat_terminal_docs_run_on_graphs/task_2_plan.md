### Task 2 — Keep a terminal run's place between two calls

**Goal:** Give a terminal run a per-branch record that outlives one call: which agents it handed out, what they have answered so far, and the few facts a headless drive holds in memory.

**Where this task stops.** It stores and reads. What a value means to the walk is Task 3's and Task 4's; which verb writes when is Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_record.py` (new)
- `devscene-flow-host/tests/test_terminal_record.py` (new)

**Work:**

- [ ] Frozen dataclasses. `StoredResult(kind, outcome, detail, failure, reason)` with `from_result` and `to_result`, which carry a GraphScene `Completed` or `Failed` there and back unchanged. `HandOut(node: str, agent: str, results: tuple[StoredResult, ...], waiting: bool)`, `waiting` being true while its agent's return is still owed. `TerminalRecord(step: str, flow: str, handed_out: tuple[HandOut, ...], row_state: Mapping[str, object], checklist: str | None, users_paths: tuple[str, ...], walk: str | None, progress: str | None)`. `step` is a new random token per hand-out, from `secrets.token_hex(4)`. `checklist` is the SHA-256 of the checklist bytes the run may commit. `users_paths` are the paths that were uncommitted when the agents went out. `walk` and `progress` are the SHA-256 of the row's saved walk file and of the docs progress file at that moment, `None` when absent.
- [ ] `TerminalRecordStore(repo_root, state_dir, branch)` with `read() -> TerminalRecord | None`, `write(record)` and `clear()`. The file is `<stateDir>/.flow_walker_state/terminal_runs/<quote(branch, safe="")>.json`, its directory name a `Final`, written whole through `records/atomic_file.py` → `replace_file`, with a `version` key. A missing file and one that does not decode are both `None`: the caller then starts the run again from the files on disk.
- [ ] `TerminalRecordStore.lock()`, one exclusive `flock` on `<file>.lock`, held by a caller for its whole call. It does not wait: a lock already held is a `TerminalBusyError` whose message says that another call for this branch is still running. It is a lock of its own and never `RefusalStore`'s, which the docs progress store takes inside a call.
- [ ] `return_file(repo_root, state_dir, branch, node) -> Path`: `<stateDir>/scratch/flow-walker-<branch_fold>/<node>.md`, with `host/screen_calls.py` → `branch_fold`. It is ignored by git and is where the session writes what an agent returned. `forget_return(path)` removes that one file, and a missing one is no error.
- [ ] A module docstring with *"The rule:"* and *"Deliberately not covered"*, naming that the record is an aid, never the truth: the checklist, the documents and the progress record are.

**Verification:**

- `test_terminal_record.py`: a round trip of a record with two hand-outs, one with an earlier `Failed("infra")` and one with a `Completed`; `None` for a missing, truncated, wrong-version and extra-key file; a branch name with a `/` staying one file; everything written staying inside `terminal_runs/`; and a second `lock()` from another open file refused while the first is held, with no wait.
- Every planted file sits under `tmp_path`.
