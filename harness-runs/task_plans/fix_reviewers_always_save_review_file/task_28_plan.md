### Task 28 — Drive the branch review's meta-review on a pass, with and without advisory findings

**Goal:** Drives of the branch-review row show that a meta-review with no Must Fix passes with its file committed beside the review it graded, and that the review's author is not dispatched again.

**Depends on:** Tasks 19, 20, 22 and 23 (the host); Task 10 — `review-plan-reviewer` returns `findings_file` on `PASS`; Task 24 — the fake agent's `review_text` entry key sets the text of the `review_<n>.md` a flat review saves.

### Targets

- `devscene-flow-host/tests/test_branch_review_drive.py`

**Work:**

- [ ] A meta `PASS` whose saved file carries only `## Should Fix` and `## Nice to Have`: `branch-reviewer` is called once, `review_plan_reviews/feat_x/review_0.md` is in the commit that carries the index and the `Bg` tick, with the text the meta-reviewer wrote, and the code-review finding is then fixed. Parametrize it with a meta `PASS` that found nothing.
- [ ] A branch review that found nothing: `returned` with `finding_count` `0` and an index with no entry. The meta-review runs and passes, the index and the meta file are committed, no implementer runs, `C` ticks, and the drive hands off `C2g`.
- [ ] `test_an_untracked_index_is_removed_before_generate` and `test_a_committed_index_is_kept_before_generate`: adjust only what Task 19's rule changes — a committed index that a killed drive modified is put back to its committed text before the dispatch.
- [ ] Update the module docstring for the routes added.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_branch_review_drive.py` passes.
- The meta-`FAIL` case still dispatches the author with the findings file's path, and its second meta file is `review_1.md`.
