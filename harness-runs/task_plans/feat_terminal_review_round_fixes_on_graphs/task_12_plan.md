### Task 12 — Prove the user's changes survive the fixes

**Goal:** Prove, in a run copy and in the main checkout, that a change the run did not make is neither discarded nor committed while a round's fixes are made, and that an edited review file or task prompt is screened before the next agent.

**Depends on:** Task 11's use of `round_planning_run.py`, whose run copy may also be the main checkout. The behaviour is Tasks 1, 3, 4 and 5's: the user's files are left out of a fix's commit, a file that holds changes of both is asked about once, what an interrupted fix changed is put back with a copy under `state/scratch/`, and an edited input file is screened again without a newer review file taking the round over.

### Targets

- `devscene-flow-host/tests/test_terminal_fixes_users_changes.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] Every case runs in both kinds of checkout. Changes the fixes have no business with, made after the plan was committed: a changed, a staged, a deleted, an untracked and a mode-changed file outside the state directory, a later finding's file, `lessons.md`, the improvement observations, another branch's plan. The round reaches `R3` and asks nothing. Each file is byte for byte as the user left it, staged where it was staged, and in no commit.
- [ ] A file the user changed that the implementer changes too: asked about once, before the commit. The user commits their part and the rest goes into the fix's commit, or commits the whole file, after which the fix still closes. The fix plan's index edited by hand is asked about before the next implementer goes out.
- [ ] The session cut while an implementer or a reviewer is out, with the changes of the first bullet on disk: typed again, only the fix's own files are put back. An edit made while a blocker's question is open, in a file the agent did not touch, stays.
- [ ] The review file and the task prompt, edited while an implementer and while a reviewer is out: screened, and where it was committed committed again as `chore: Commit re-screened input edit for feat_x`, before the next agent goes out. The open fix is done again from its implementer, with a copy of what it had changed. An unsafe edit ends the round with the file named. A newer review file starts no round until the next `run`, alone and combined with an edited task prompt: on disk before the edit is found, and dropped while the re-screen's reviewer is out. The newer file is screened with the edited one, the ledger stays the older round's, and that round goes on with its open fix up to `R3`.
- [ ] The edits the run cannot tell from its own, each asserted as what happens, so that the documentation can list them: one made while an agent of a fix is out, one between a cut session or killed call and the next command, one before a session takes over from a headless run that stopped inside a fix, one a headless run finds when it takes over an unfinished fix, a tick set by hand in the plan's index, and an edit of the ledger or of the run reports record.

**Verification:**

- Each case compares the working tree, git's index and every commit's files with literals, and states each question's text.
- The module docstring lists what cannot be told apart, each with the case that shows it.
- No case finds a `git stash`, a reset or a restore issued by the typed route: a `git` first on `PATH` records every command.

**Deviations from plan:**

- `devscene-flow-host/tests/test_terminal_round_users_changes.py` is edited too: its recording `git` moved to `round_planning_run.py` as `RecordedGit`, which both suites use.
- The artifact commits of `round_planning_run.py`'s planted wrapper took a file the user had staged, which the real wrapper leaves out. They now commit their own paths alone. The other suites over that run were not run here: deferred to the Run gates phase.
- With a reviewer out, a passed fix is committed before the edited input is screened, so nothing of it is done again. The fix that is done again is a failed one. Both are cases.
- An edit made after a call killed at a commit is told apart. The one that is not follows a call killed after the walk reached an agent and before its hand-out was saved, so `RecordedGit.kill_once` makes that kill.
- An untracked file under the state directory that a headless run finds in an unfinished fix is not discarded: it goes into the fix's commit. The case and the docstring say so, for the documentation to list.
- **Assumption:** an edit made at a blocker's question in a file the agent did touch is left to `test_terminal_loop.py`, since the plan names only the untouched one. Reversible: one test case.
