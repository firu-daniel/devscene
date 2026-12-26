### Task 5 — Keep the user's files safe around a review

**Goal:** `host/terminal_loop.py` serves a row with a review generator: an interrupted review is undone without touching the user's files, the user's changes in a review's own files are asked about before a reviewer could overwrite them, and a review's commits leave the user's files out.

**Depends on:**

- Task 3: `TaskFiles(repo_root, state_dir, branch, walker, row, *, resumes)` with `users_under(paths)`, `restarted(kept)` and `for_commit(index, within=None)`, beside `to_undo()`, `ask(paths)`, `hand_out(unit)`, `closed()` and `save()`.
- Task 4: `state()` / `restored(…)` of `ReviewMemory` and `ReviewAnswers`.

**Where this task stops.** Building the drive, and writing the question for a refusal of `prepare_review`, are Task 6's. `loop_run.py` still refuses a review row in a terminal until then.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/tests/test_terminal_loop.py`
- `devscene-flow-host/tests/test_terminal_implementation_users_changes.py` (its literals of the three reworded causes; nothing else)

**Work:**

- [ ] `TerminalLoop.prepare_review(…) -> str | None`, called before a walk starts at `generate` or `answer`, in place of the headless drive's `clear_stale_review`, which would discard the user's edits. It answers a one-line refusal, or `None`. An exception of its checks is a refusal worded by `UNCHECKED_CAUSE`. In order:
  - With a unit open, what the interrupted review changed is put back through `set_aside`, with the note that names the files and the folder of the copies. The meta-review folder is left out of that, as in a headless run, and its files go to `restarted(kept)`. Files that hold changes of both, or that a git filter applies to, refuse once, after `ask`.
  - A change of the user's in the review's index or findings folder refuses, every time, for as long as it stands. The text names the files and says to commit them, or to move away one no commit holds.
  - Then `save()`, before the walk moves.
- [ ] `GuardedLoopFunctions` at `commit_review` and `commit_questions`: a file that holds changes of both, in the index, the findings folder or the meta-review folder, refuses once and is then taken as it is. The user's files go into the leave-out list. A commit that landed closes the unit. A user who committed a file themselves changes no work demand here. The guards at `pick_entry` and `commit_entry` hold for a finding as for a task, over the row's own index. Three causes are reworded to fit a task, a finding and a review, each in the one place named and otherwise as it is:
  - `INDEX_CHANGED_CAUSE` reads in full `{index} has changes that no commit holds. Commit it, then answer.`, without "the story index".
  - `UNDO_SHARED_CAUSE`: `Take the task's part out, then answer.` becomes `Take that part out, then answer.`
  - `COMMIT_SHARED_CAUSE`: `goes into the task's commit.` becomes `goes into that commit.`
- [ ] The hand-out: at a review node the open unit is the generator's label, at `implement` the entry's. The prompt is built only over a screened task prompt, for a reviewer too. The heartbeat comes from Task 4's callable, so a review's other lines are notes.
- [ ] The row's state gains `review`, holding the two states of Task 4, `null` on a row without a generator. One that does not decode is a `ValueError` worded `BAD_ROW_STATE`.
- [ ] Answers: a pair still pending for the review's index (`records/review_park.py` → `pending_review_answers`) is not used when the walk starts. It is used once a commit of the review lands after its delivery. An answered push failure at the same node, `questions_push`, is a function node's as before. The module docstring states every rule above.

**Verification:**

- `test_terminal_loop.py`, with literals, over the real `task_architecture_review` and `task_branch_review` graphs and a planted repository: each refusal's text, asked once or every time as stated; what is on disk, in the copies and in the leave-out list after it; the meta-review file of an interrupted review still there and committed with the next one.
- A review question answered, then the reviewer started again after an unusable return: the pair is in both prompts, and is used only by the call whose commit lands.
- A state of the implementation row, and one of a review row, each restored in a new object; every wrong shape refused.
- That file's cases for the implementation row keep their expected values, but for the reworded causes.
- `test_terminal_implementation_users_changes.py` asserts the same new wording of the three causes, each literal written out as the **Work:** list gives it. Its diff changes only those literals.

**Deviations from plan:**

- `prepare_review` calls `restarted(kept)` only when a meta-review file is kept, and `closed()` when nothing of the review is left. With the unit kept open, a file the user edits again between a refusal and the next call counts as changed by both, and the question would blame the review for it. The next hand-out records the same `users` either way. With a meta-review file kept, such an edit is still asked about once.
- **Assumption:** a meta-review file of an interrupted review that the user changed too is not kept as the run's: it counts as the user's and stays out of the commit, since nothing asks about it before the review starts. Reversible: one line of `_put_back`.
- **Assumption:** `GuardedLoopFunctions` takes `generator`, `None` by default, because its caller `loop_run.py` is Task 6's. A review's commit without it is refused. Reversible: Task 6 passes `generator=row.generator` and may make it required.
- A file asked about at `commit_questions` is not committed as it is by the next call. An answered park there starts the review over (`host/loop_entry.py` → `decide_loop_entry`), so `prepare_review` takes the file as the user's.
- The row-state literal of the implementation row in `test_terminal_loop.py` gains `"review": None`, as the state does.
- The review cases of `test_terminal_loop.py` compose the drive themselves, because `run_entry_loop` refuses a review row in a terminal until Task 6.
