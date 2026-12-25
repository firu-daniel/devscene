### Task 3 — Tell the user's files from a review's

**Goal:** `TaskFiles`, which tells the user's uncommitted files from a task's, does the same for every row of the unit loop: for a review while its reviewers are out, and for each of its findings while an implementer is out.

**What exists.** `host/task_files.py` keeps one record per branch in `<stateDir>/.flow_walker_state/task_files/<branch>.json`: the open unit, the user's files with fingerprints (`users`), the unit's (`runs`), the files asked about (`asked`) and the stamp of the saved walk. It knows the implementation row only: it reads `TASK_ROW`'s index and no review node. The review rows are `host/loop_rows.py` → `PARITY_ROW`, `ARCHITECTURE_ROW`, `CODE_REVIEW_ROW` and `SKEPTIC_REVIEW_ROW`, each with a `generator`.

**Where this task stops.** Putting files back, asking the user and committing are Task 5's. `moved_the_walk_last` is removed in Task 7, not here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/task_files.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` (its `TaskFiles(…)` call passes the row; nothing else)
- `devscene-flow-host/tests/test_task_files.py`
- `devscene-flow-host/tests/test_terminal_loop.py` (its one `TaskFiles(…)` call, in `test_a_check_that_raises_is_the_calls_failure_and_names_no_machine_path`, passes `TASK_ROW`, which the file already imports; nothing else)

**Work:**

- [ ] `TaskFiles(repo_root, state_dir, branch, walker, row, *, resumes)` takes the `LoopRow`. The record gains `flow`, the walk's flow, and its version becomes 2, so an older record reads as none. A record holds on *no walk saved* only when its `flow` is this walk's. One of another flow leaves no unit open and every change the user's. Without this, a finding left open in one review would have the next review undo the user's files. `moved_the_walk_last` compares the flow too.
- [ ] Which unit is open when another route moved the walk (`_unit_of_walk`), for the walk's own row:
  - at `generate`, `answer`, `revise`, `meta`, `commit_review` or `commit_questions`, `row.generator.label`, unless `HEAD`'s ledger has `generator.review_entry` resolved;
  - at `implement`, `advance` or `commit`, the first entry open in `HEAD`'s copy of the row's own index, labelled by the row;
  - at `pick`, the record's own `unit` when the record is of this flow and that unit is still the first one open there, so a call killed right after the walk restarted does not lose the interrupted unit. At any other node, none.
- [ ] New answers for a review: `users_under(paths)`, the changes at or under the given repo-relative paths that are the user's, files asked about included; `restarted(kept)`, which keeps the unit open, takes every present change but `kept` as `users`, `kept` as `runs`, and clears `asked`; and `for_commit(index, within=None)`, which with `within` names as shared only paths at or under it.
- [ ] The module docstring: the rule for a review, and under *"What cannot be told apart"* the same cases for a reviewer as for an implementer. It keeps its name, although it now covers reviews.

**Verification:**

- `test_task_files.py`, literals throughout, over planted repositories and the real `task_branch_review` and `task_architecture_review` graphs: the user's, the reviewer's and shared files in the index, the findings folder and the meta-review folder, at hand-out, return and commit.
- A record of the architecture row with an open finding, then a `TaskFiles` for the branch-review row with no saved walk: no unit is open and `to_undo()` names nothing.
- Each node of the second bullet, with the other route's walk planted there, the review entry open and resolved in `HEAD`; and the call killed at `pick`.
- The cases of the implementation row keep their expected values, except for the constructor's new argument and the record's new field.

**Deviations from plan:**

- The second Work bullet's `pick` rule applies only to a row with a review generator. On the implementation row it contradicts the last Verification bullet: `test_another_route_outside_a_task_has_none_open[pick]` plants a record with `Task 1` open and a walk started again at `pick`, and expects no unit open. The story's *"a task run's start, planning and implementation behave as before"* says the same. So a task whose call is killed right after the walk restarted at `pick` still counts its agent's files as the user's, as before this task; the module docstring says so.
- **Assumption:** `within` is a collection of files and folders, as `users_under`'s `paths` is, because a review's commit takes three places. A shared file outside it is named nowhere, the leave-out list included. Reversible: no caller passes `within` until Task 5.
