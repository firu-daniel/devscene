### Task 11 — Prove the user's changes survive the implementation

**Goal:** Prove that a typed implementation neither discards nor commits a change the user made, in a run copy and in the main checkout, apart from an edit of the task prompt, which is screened and then committed alone.

**Depends on:** Task 9's planted run with a committed plan. The behaviour is Task 6's: the user's files are left out of a task's commit, a file that holds changes of both is asked about once, and what an interrupted task changed is put back with a copy kept under `state/scratch/`.

### Targets

- `devscene-flow-host/tests/test_terminal_implementation_users_changes.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] Every case runs in a run copy and in the main checkout. Changes the tasks have no business with, made before the run: a changed, a staged, a deleted, an untracked and a mode-changed file outside the state directory, a task file of a later task, another branch's plan. The run reaches `A` and asks nothing. Each is byte for byte as the user left it, staged where it was staged, and in no commit.
- [ ] A file the user changed that the implementer changes too: asked once, before the commit. Then two ways on: the user commits their part and the rest goes into the task's commit, or commits the whole file, after which the task still closes. The story index edited by hand is asked about before the next implementer goes out.
- [ ] The session cut while an implementer is out, with the changes of the first bullet on disk: typed again, only the implementer's files are put back. An edit made after the cut is put back too, and its copy holds it, which the note names.
- [ ] An edit made while a blocker's question is open, in a file the agent did not touch, stays. One in a file the agent did touch is asked about.
- [ ] The task prompt, edited before the run and while an implementer is out: the task is committed without it, then it is screened and committed as `chore: Commit re-screened input edit for feat_x` before the next implementer goes out. An unsafe edit ends the run with `reason: unsafe`.

**Verification:**

- Each case compares the working tree, git's index and every commit's files with literals.
- The module docstring lists what cannot be told apart, with the case that shows it: an edit made while an implementer is out, one made between a cut session and the next command, one made before a session takes over from a headless run that stopped inside a task, and a tick set by hand in the story index, which is taken back.

**Deviations from plan:**

- `test_terminal_implementation_interruptions.py` changed too: its reader of the copies under `state/scratch/` moved to `task_planning_run.py` as `set_aside_copies`, so both suites use one. No case or expected value of it changed.
