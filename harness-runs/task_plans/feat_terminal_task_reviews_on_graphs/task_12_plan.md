### Task 12 — Prove the user's changes survive the reviews

**Goal:** Prove that typed reviews and their fixes neither discard nor commit a change the user made, a review's own files included, in a run copy and in the main checkout, apart from an edit of the task prompt, which is screened and then committed alone.

**Depends on:** Task 9's planted run. The behaviour is Task 5's: before a reviewer goes out, a change of the user's in the review's index or findings folder is asked about for as long as it stands; a file that holds changes of both is asked about once before a commit and then taken as it is; every other file of the user's is left out of the commit; what an interrupted agent changed is put back with a copy under `state/scratch/`.

### Targets

- `devscene-flow-host/tests/test_terminal_reviews_users_changes.py` (new)
- `devscene-flow-host/tests/task_planning_run.py`

**Work:**

- [ ] Every case runs in a run copy and in the main checkout. Changes the reviews have no business with, made before the run: a changed, a staged, a deleted, an untracked and a mode-changed source file, a task file of the plan, another branch's review, a file in the meta-review folder. The run reaches `C2f` and asks nothing about them. Each is byte for byte as the user left it, staged where it was staged, and in no commit.
- [ ] A review's own files: an index of the user's before the first review; a committed finding edited while a reviewer's question is open; a new file in the findings folder. Each is asked about before the reviewer goes out, asked again while it stands, and gone on from once it is committed or moved away.
- [ ] A file both changed: a source file the fix's implementer changes too, asked about once before that commit; a finding's detail file edited while a refused commit's question is open; a review index edited by hand between two fixes.
- [ ] The session cut at a reviewer and at a fix with the first bullet's changes on disk: only the agent's files are put back. An edit made after the cut is put back too, and its copy holds it.
- [ ] The task prompt edited while a reviewer, a meta-reviewer and the last fix's implementer are out: what was returned is taken, then the edit is screened and committed as `chore: Commit re-screened input edit for feat_x` before the next agent or the hand-off. An unsafe edit ends the run with `reason: unsafe`.

**Verification:**

- Each case compares the working tree, git's index and every commit's files with literals.
- The module docstring lists what cannot be told apart in the reviews, each with the case that shows it, in the words of `host/task_files.py`'s docstring: an edit made while an agent is out, one made between a cut session and the next command, one made before a session takes over from a headless run that stopped inside a review or a fix, and a tick set by hand in a review's index, which is taken back.
