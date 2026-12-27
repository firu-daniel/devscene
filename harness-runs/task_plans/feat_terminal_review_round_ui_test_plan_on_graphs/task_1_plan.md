### Task 1 — Keep the user's UI-test plan edits out of an update

**Goal:** The flow host can say which uncommitted UI-test plan files are the user's, and `UiTestPlanExecutor` can run in a call that hands its writer out and in the later call that takes the writer's return.

**What is there.**

- `UiTestPlanExecutor.run` writes the started update's record with `written` `null`, returns the plan's files to `HEAD`, then runs the writer. In a typed run the same method runs again when the return is there to be taken. That second start would throw the writer's work away.
- `host/fix_plan_dispatch.py` owns the hand-out of a writer run that spans two calls: the frozen dataclass `WriterHandOut`, with `owed: Callable[[], bool]` and `users_files: Callable[[], Sequence[str]]`, and the exception `UsersFilesInTheWay(paths)`. `FixPlanExecutor` uses both.
- `UiTestUpdateStore` keeps the round and, once the writer returned, the state of each file it left. The record is cleared when the update is committed, or when a writer ended without a plan and its files were put back.

**Where this task stops.** It changes no caller. Task 2 passes the new argument. A headless drive passes none and behaves as before, its record included.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/open_ui_test_update.py`
- `devscene-flow-host/src/devscene_flow_host/host/ui_test_plan_dispatch.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_dispatch.py` (the docstring of `WriterHandOut` only)
- `devscene-flow-host/tests/test_open_ui_test_update.py`
- `devscene-flow-host/tests/test_ui_test_plan_dispatch.py`

**Work:**

- [ ] `users_plan_changes(repo_root, state_dir, branch, number) -> tuple[str, ...]` in `open_ui_test_update.py`, sorted, over `plan_changes` less what `records/git_tracked.py` → `stored_as_committed` names. It looks at the record:
  - none, or one of another round: every changed file is the user's;
  - `written` holds states: a file whose state differs from its entry, or that has none, is the user's;
  - `written` is `null`, or the record cannot be decoded: none is, because the run cannot tell.
- [ ] `UiTestPlanExecutor(…, hand_out: WriterHandOut | None = None)`, with `WriterHandOut` and `UsersFilesInTheWay` imported from `host/fix_plan_dispatch.py`; define no second class for either. With it, `run` skips the start while `owed()` is true. Otherwise it calls `users_files()` in a thread, before the record is written or a file is put back. A non-empty answer raises `UsersFilesInTheWay` with those paths, and an exception from the callable propagates; either way nothing has changed.
- [ ] With `hand_out`, both places that put the plan back go through `host/set_aside.py` → `set_aside`, over the paths `plan_changes` names. So a file git ignores stays, and what is put back is copied first. One narrated line names the files and the copies' folder. With nothing changed there is no copy and no line.
- [ ] With `hand_out`, a `questions` return naming the index records what the writer left in `written`, as `returned` does, so that an edit made after a refused commit of it can be told.
- [ ] In `fix_plan_dispatch.py`, the docstring of `WriterHandOut` says `users_files` names the user's changes among the files the writer's start returns to `HEAD`, which holds for both executors; its fields stay as they are. Update the docstrings of the two other modules, **What cannot be told apart** included: with a `hand_out`, an edit made while the writer is out, and one made after a session or a run ended with it out. Under *"Deliberately not covered"*: a plan file a git filter applies to.

**Verification:**

- `test_open_ui_test_update.py`: each arm above, with a changed, a new and a deleted file, literal paths, and a file equal to `HEAD` in the form git stores.
- `test_ui_test_plan_dispatch.py`: with `owed` true the files the writer left are untouched and end in `written`. With `users_files` naming a file, `UsersFilesInTheWay` carries it; with `users_files` raising, that exception comes through. In both, the inner executor does not run, and record and files keep their bytes. A cut writer's index and new file are back at `HEAD` with copies under `state/scratch/`, and an ignored file in the plan's folder is still there. A blocker after the writer wrote does the same.
- The cases already in both files pass unchanged.
