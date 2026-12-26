### Task 5 — Guard the closing steps that start no agent

**Goal:** In a typed run the observations, digest and run-complete rows ask before they overwrite or commit a change of the user's, over the same graphs and functions as a headless run.

**Depends on:**

- Task 3: `ObservationsFunctions` writes the closing entries and the session's notes.
- Task 4: `users_closing_changes(repo_root, state_dir, branch, *, main_repo, home, observations, graphs)` names the closing files the user changed, and the record's `note(rel)` remembers the bytes the run left in a file.

**Where this task stops.** The statistics row, whose graph starts with an agent, is Task 6's. The command drives none of these rows yet; Task 8 adds them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_closing.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/observations_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_run.py`
- `devscene-flow-host/tests/test_terminal_closing.py` (new)

**Work:**

- [ ] `GuardedClosingFunctions`, a `FunctionHost` around a row's own. Before a function that writes or commits a closing file runs, it asks for the user's changes and looks at that function's file alone. A change is `Failed("agent", …)` worded `USERS_CHANGES_CAUSE` and an error of the check is `NOT_CHECKED_CAUSE`, both from `host/users_changes.py`, with machine paths taken out and the inner function not run. Each of these nodes routes `error` to `<ask>` and resumes at itself, so the answer has the file checked again.
- [ ] What it looks at: `write_closing_observations` and `commit_observations`, the observations file; `write_clarification_digest` and `commit_clarification_digest`, the digest; `write_run_summary` and `commit_run_summary`, the summary. `check_run_complete` and the three ticks touch none of these files and are not guarded. Task 6 adds `commit_statistics` to the table.
- [ ] After an inner function returns, whatever it answered, the guard stores the digest of its file while the file differs from `HEAD`, and drops it otherwise. So a new file a refused commit left on disk stays the run's.
- [ ] Each of the three rows puts the guard before its functions only with `request.terminal`, and gives it `request.main_repo` and `request.environ.get("HOME")` for the check's `main_repo` and `home`, the values `clarification_digest_run.py` gives the digest's writer. Without a terminal nothing in the row changes. Module docstrings say what differs.

**Verification:**

- `test_terminal_closing.py`, over an inner host that records its calls: for each function, a change in its own file refuses with the whole sentence asserted and the inner one not run, and a change in another closing file lets it run.
- Over the real graphs, each row in a typed run: from its first node to its tick; asked about a user's change, asked again when the answer changes nothing, and gone on once the change is committed or moved away; and a commit refused, with the file left on disk not asked about in the next call.
- A failed completion check is `park`, its question names the open entries, and an answer runs the check again.
- A failure of a write or a commit is narrated and the row reaches its tick.

**Deviations from plan:**

- `devscene-flow-host/src/devscene_flow_host/host/closing_files.py`, not a listed target, is changed: a `graphs` that lacks the statistics graph now counts as no saved walk of that row. A `RowRequest` holds its own row's graph alone, so a user's change in the statistics file raised a `KeyError` in the three rows' check, which would have been asked about as a check that failed. The guard looks at its own function's file alone, so the answer for the statistics does not reach these rows; Task 6's row passes its own graph, which is the one needed.
- **Assumption:** an error while the digest is stored after a function has run is one narrated line and changes no answer, because the function's effect has already happened. At worst the next call asks one needless question. Reversible: one `except` in `GuardedClosingFunctions.run`.
