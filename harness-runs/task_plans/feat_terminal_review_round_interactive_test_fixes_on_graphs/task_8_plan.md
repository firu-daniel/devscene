### Task 8 — Play the fixes' agents in the planted rounds

**Goal:** Have the stand-in session of the test suites start the implementers and the reviewers the flow host names, instead of making, reviewing and committing a round's test fixes itself.

**Depends on:** Task 5, after which a typed round answers a failed test round with `action: dispatch` for `layer-implementer` at node `implement`, then for `layer-reviewer` at node `review`, per layer of each finding, and commits each finding itself with `--unit review_item --plan <the test round's list> --findings <item folder>`. The reviewer's prompt has the lines `task_file: state/qa_reviews/…`, `findings_folder: state/qa_review_point_reviews/<list's folder>/item_<n>/` and `iteration: <next free number>`.

**Where this task stops.** Task 10 takes the hand-over's own fields out of the stand-in, and Tasks 11 to 15 bring the suites in line.

### Targets

- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/round_planning_run.py`
- `devscene-flow-host/tests/test_round_planning_run.py`

**Work:**

- [ ] `terminal_docs_run.py`: remove `_Session._has_fixed`, the branch of `drive` that types `run` again at `R4`, `_FIXES_ENTRY` and `_TEST_FIX_REVIEWS`. In a round too, `fixes` holds the files of the next implementer of a test finding, one item per implementer, so a finding over two layers takes two, as in a task run. An implementer for which `fixes` holds nothing takes its next answer of `answers`.
- [ ] A `layer-reviewer` whose prompt names a finding of the interactive tests takes its next answer of `answers`; with none left it passes: it writes `PASS_BODY` to `review_<iteration>.md` in the `findings_folder:` its prompt names and returns that file. So a case scripts only the reviews it is about. A reviewer of any other fix is played as before.
- [ ] `round_planning_run.py`: `reviews_test_round_fix(n, i=0, *, folder=1, passed=True, layer=None)`, the answer of a reviewer about the finding at place `n` of the list in test round folder `folder`, built like `reviews_fix`; and a commit name for one fix of such a list, so that `kill_at_commit`, `kill_at_push_after`, `refuse_commit_of` and `hold_push_after` can name it. The planted wrapper already spells it `ui-findings-<j>-<k>`.
- [ ] Bring both module docstrings in line. In `test_round_planning_run.py`: the case of a failed test round between the update and the gates now has its implementer and its reviewer among the agents; one case for a failed and a passed review by the new helper; and one for a kill at the commit of a named fix. The case of a session's note at `R4` plants the note before the drive instead.

**Verification:**

- `test_round_planning_run.py` and `test_task_planning_run.py` pass.
- `git grep -n "_has_fixed\|_FIXES_ENTRY\|_TEST_FIX_REVIEWS" -- devscene-flow-host/tests` prints nothing.
