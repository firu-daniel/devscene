### Task 2 — Tell the user's files from a task's

**Goal:** A new module, `host/task_files.py`, says for a task run typed in a terminal which uncommitted files are the user's and which the task's implementer changed, and remembers it between two calls.

**Where this task stops.** The module reads and judges, and writes only its own two files. Putting files back is Task 3's. Calling it from the loop is Task 6's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/task_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/store.py`
- `devscene-flow-host/tests/test_task_files.py` (new)
- `devscene-flow-host/tests/test_store.py`

**Work:**

- [ ] `store.py`: `saved_walk_stamp(repo_root, state_dir, branch, flow) -> str | None`, the walk file's SHA-256 and its `st_mtime_ns` joined by `:`, `None` with no file. Two walks that stand at the same node have the same bytes, so the digest alone cannot show that another run went on.
- [ ] The record, `<stateDir>/.flow_walker_state/task_files/<percent-encoded branch>.json`, written whole under `RefusalStore`'s lock, `None` when absent or undecodable: `unit`, the task whose agent went out and whose commit has not landed, or `null` exactly when no task is open; `users`, with its fingerprint each path uncommitted at that hand-out or, with `unit` `null`, each change present at the save; `runs`, the same for what the task changed, `null` while its agent is out; `asked`, the paths the user was asked about; `walk`, the stamp. A fingerprint is `records/git_tracked.py` → `uncommitted_changes`' value. Paths of `stored_as_committed` are nobody's change.
- [ ] `TaskFiles(repo_root, state_dir, branch, walker, *, resumes)` reads the record and the saved walk once, before the caller moves the walk:
  - *Recorded*, when the stamps match or no walk is saved: the record holds. With a task open, `resumes` false and `runs` `null`, the session ended while the agent was out, so every change that is not in `users` with its fingerprint becomes `runs`.
  - *Another route went on*, with a saved walk and no matching record: when the walk stands at `implement`, `advance` or `commit`, a task is open and every change is the run's but those in the record's `users` with their fingerprint. `unit` becomes the label of the first entry open in `HEAD`'s story index (`records/readiness.py` → `read_committed_readiness`), so that a save keeps the task open; with none open there, no task is open. At any other node, or with a walk that cannot be read, no task is open.
  - With no task open, every change is the user's.
- [ ] The judgement of each change: the improvement observations file, the run reports record and the flow-progress ledger are not judged; the task prompt is always the user's; a path of `users` with its fingerprint is the user's, with another one *shared*; a path of `runs` with its fingerprint is the run's, with another one shared; any other is the user's. Methods: `hand_out(unit)` keeps `users` and `asked` when that unit is already open, else takes every present change as `users`, and sets `runs` to `null`; `returned()` sets `runs`; `to_undo()` and `for_commit(index)` answer the run's paths and the shared ones; `ask(paths)` adds to `asked` and refreshes `runs`; `closed()` sets `unit` to `null`; `save()` writes the record with the present stamp. With no task open it first takes every present change afresh as `users`, so that a call killed after the walk moved to `implement` and before the hand-out was saved leaves a record that names the user's files; with a task open it leaves `users` as it is. A shared path already in `asked` counts as the user's in `to_undo()` and as the run's in `for_commit()`. `for_commit` also counts the story index as shared when it is the user's, since the commit takes it whole, and says whether an asked path is no longer uncommitted.
- [ ] `leave_out_file()` writes the user's paths of the last `for_commit` NUL-separated to `task_files/<percent-encoded branch>.leave-out` and returns its repo-relative path, or `None` when there are none.

**Verification:**

- `test_task_files.py`, over a planted repository, one case per rule above with literal paths: a modified, a deleted, a staged, an untracked and a mode-changed file; a file of the user's the agent changed too; one the user edits after the return; a second hand-out of the same task keeping the first one's `users`; each of the three situations, the second at each node.
- A record saved with no task open, once as a run's first and once after `closed()` with a file the user added since the last hand-out; then the walk moved to `implement` with no hand-out saved. A new `TaskFiles` finds the user's files, tracked and untracked, to be the user's, and `to_undo()` names none of them. A `hand_out` of the next task still takes `users` afresh.
- *Another route* with a task open over a record whose `unit` is `null`: after `save()`, a new `TaskFiles` still finds the task open, and `to_undo()` still names what its agent left.
- A record of a session's hand-out beside a walk rewritten with the same bytes is *another route*.
- The docstring's list *"What cannot be told apart"* names: an edit made while the implementer is out; one made between a session that ended while an implementer was out, or a call killed after the task was picked and before its hand-out was saved, and the next typed command; and one made before a session takes over from a headless run that stopped inside a task.

**Deviations from plan:**

- `ask` refreshes the fingerprint of the asked paths alone, not of every path of `runs`. A path of the task's that the user edited and was not asked about would otherwise pass as the run's.
- A path in `asked` is judged before `runs`. With its fingerprint refreshed it would otherwise count as the run's in `to_undo()`, and what the user was told is theirs would be undone.
- `closed()` also empties `runs` and `asked`, which belong to the closed task.
- `TaskFiles.unit` is a read-only property the plan does not name: Task 6 needs to know whether a task is open and which one.
- **Assumption:** in *another route went on*, `asked` starts empty, so a shared file is asked about again. Reversible: one assignment, and asking twice loses nothing.
- **Assumption:** a committed story index that cannot be read is a `RecordError` out of `TaskFiles(…)`, not "no task open". Reversible: one `except`.
- For Task 6: an unchanged file with a `filter` attribute whose stored form differs from the disk's (Git LFS) is always in `uncommitted_changes`. With no record beside a walk that stands inside a task, `to_undo()` names it, and Task 3's `set_aside` refuses such a path.
