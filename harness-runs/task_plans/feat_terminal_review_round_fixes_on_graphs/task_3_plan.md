### Task 3 — Let one call of a typed run hold a round's fix

**Goal:** `TerminalLoop` and `GuardedLoopFunctions` serve a user-review round's fixes: the user's files stay out of a fix's commit, an interrupted fix is put back with a copy, and its failed reviews still count.

**Depends on:**

- Task 1: `TaskFiles(…, fix_round=<number>)`, with units named by `park_unit`, such as `Finding 1 of user-review round 1`.
- Task 2: `FixItemAnswers(…, undelivered=…)` and `require_screened_fixes(repo_root, state_dir, branch, number)`, which raises `PromptEdited`.

**What a headless run does with an interrupted fix.** It returns the run copy to `HEAD` but leaves the fix's uncommitted review files, `<stateDir>/user_review_fix_plan_point_reviews/<branch>_fix_plan/item_<K>/review_<i>.md`. `LayerReviews` counts them against the limit of five, and the next implementer is given the latest one.

**Where this task stops.** Task 4 composes the drive with these pieces and tests them over the graph.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py`
- `devscene-flow-host/tests/test_terminal_loop.py`

**Work:**

- [ ] `TerminalLoop(…, fix_round: int | None = None)`. With a number it builds `TaskFiles` with it, checks the inputs before each prompt by `require_screened_fixes` in place of `require_screened_prompt`, and hands units out by `park_unit`. Review generators and fix rounds never meet on one row.
- [ ] `TerminalLoop.fix_answers()` returns one `FixItemAnswers` over the graph and row, `undelivered` being `push` and `close_push`. `consumed()` is then empty until `walk_moves` was called, and after it `FixItemAnswers.consumed` of the nodes the walk still waits at: the node or nodes of a pending dispatch or call, none at a park or an end.
- [ ] `GuardedLoopFunctions` at `pick_entry`, on a row with a `findings_folder`: what the open fix left is put back and copied aside, but for the files under that fix's findings folder. With such files left, `TaskFiles.restarted(<them>)` keeps the fix open and them the run's, so that its commit takes them. With none, `closed()` as today.
- [ ] The texts name a finding where the row has no generator but fixes findings: *"the finding"* in place of *"the task"* in the question before a commit.
- [ ] Update the docstring, which says today that a row with fix items is not covered. `host/terminal_gates.py`, which also uses `GuardedLoopFunctions` and `put_back`, keeps its behaviour with no edit.

**Verification:**

- `test_terminal_loop.py`, with literals: an open fix with a changed source file, a new file and two failed reviews; after `pick_entry` the first two are at `HEAD` with a copy under `state/scratch/`, both reviews are on disk, and the next commit's leave-out list holds neither review.
- A file the user and the fix both changed is asked about once, then taken as the user's. A review file the user edited is asked about before the commit.
- `consumed()` before the walk moved, at a pending `implement`, and after a park at the same node was raised again.
- The cases for tasks and reviews pass unchanged.

**Deviations from plan:**

- `host/task_files.py` and `tests/test_task_files.py` changed too. `TaskFiles.restarted` takes a second argument, `shared`. With `kept` alone, a review file of an interrupted fix that the user had edited became the user's, or the run's at the next return, so no question came before the commit. A `shared` file stays shared until the user is asked about it.
- `GuardedLoopFunctions` takes `row` in place of `generator`, because it needs the row's findings folder and its word as well. `host/loop_run.py` therefore changed in one argument. `host/terminal_gates.py` passes neither and is not edited.
- **Assumption:** "review file" in the second verification bullet is the fix's own `item_<K>/review_<i>.md`, since the round's user-review files are never asked about (Task 1). Reversible: one branch in `_before_pick`.
