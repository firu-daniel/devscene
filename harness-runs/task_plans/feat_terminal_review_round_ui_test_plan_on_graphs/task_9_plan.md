### Task 9 — Prove the user's changes survive the update

**Goal:** Prove, in a run copy and in the main checkout, that a change the run did not make is neither discarded nor committed while a round's UI-test plan is updated, and that an edited review file or task prompt is screened before the next agent.

**Depends on:** Task 5: `round_planning_run.py` → `plant_fixed`, whose run copy may also be the main checkout, and `RecordedGit`. The behaviour is Tasks 1 to 3's: a plan file the user changed is asked about before the writer goes out, what a cut writer left is put back with a copy under `state/scratch/`, and the round follows its own ledger until `RU` is resolved, also in the `run` after an answered question.

### Targets

- `devscene-flow-host/tests/test_terminal_ui_test_plan_users_changes.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] Every case runs in both kinds of checkout. Changes the update has no business with, made before the writer goes out: a changed, a staged, a deleted, an untracked and a mode-changed file outside the state directory, `lessons.md`, the improvement observations, another branch's UI-test plan, and a file git ignores in this branch's plan folder. The round reaches `RU` and asks nothing. Each file is as the user left it, staged where it was staged, and in no commit.
- [ ] A plan file the user changed, added or deleted before the update, at a blocker's question, and at a refused commit's question: asked about with the file named, no writer started, the file untouched. Answered with nothing done, it is asked again. Committed, or moved away when it was new, the update goes on over it, and the user's committed edit is in the plan the writer starts from.
- [ ] The review file and the task prompt, edited before the writer goes out and while it is out: screened, and committed as `chore: Commit re-screened input edit for feat_x` where a commit held the file. An edit found before the writer is screened first; one made while it is out is screened after its update is committed, and no second writer goes out. An unsafe edit ends the round with the file named.
- [ ] A newer review file dropped while the writer is out: the prompt, the commit and the ledger are the older round's, and the newer round starts with the next `run`. Dropped while a question of the update is open: the answer continues the older round's update up to `RU`, with that round's prompt, commit and ledger, and the newer round starts with the next `run` after it.
- [ ] The edits the run cannot tell from its own, each asserted as what happens and whether a copy is kept, so that the documentation can list them: one in the plan while the writer is out; one after a session ended or a call was killed with the writer out; one after a headless run stopped there, before a session takes over; one a headless run finds in an update a session left unfinished; an edit of the ledger or of the run reports record.

**Verification:**

- Each case compares the working tree, git's index and every commit's files with literals, and states each question's text.
- The module docstring lists what cannot be told apart, each with the case that shows it.
- `RecordedGit` finds no `git stash`, reset or restore issued by the typed route.

**Deviations from plan:**

- `devscene-flow-host/tests/round_planning_run.py` is a target and is unchanged: `plant_fixed`, `RecordedGit` and the main checkout as the run copy, all there since Task 5, were enough for every case.
