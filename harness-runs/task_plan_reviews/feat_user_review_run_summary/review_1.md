# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`put_back_summary` leaves the summary modified when git cannot unstage it** — `task_9_plan.md`
   The bullet clears the index first and rewrites the file second, and turns a non-zero `git reset` into a `RecordError`. So a failed unstage ends the function before the rewrite. The file's bytes are what the next launch checks: `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` → `modified_tracked_files` compares the disk with `HEAD`, so a restored file parks nothing even while it is still staged, and an unrestored one parks the round. `git reset` needs `.git/index.lock`. It fails while another process holds that lock, and `docs/sandbox-verification.md` rows G1 and CS6 record the sandbox refusing it in a linked worktree and in a job's checkout. After exit 1 the file may be modified and not staged, so the reset that blocks the rewrite is not even needed. Both existing versions of this step restore the bytes whatever the unstage does: `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` → `put_back` (*"A failed unstaging is raised only after the file was put back, since only the unstaging needs git's index lock"*) and `host/clarification_digest_step.py` → `_put_back`, which restores before it unstages. The task's one failure test, *"a failed git call is a `RecordError`"*, would pass with the file left modified.
   **Raised against:** "Otherwise it clears the file from the index with `run_git(repo_root, "reset", "-q", "HEAD", "--", <rel>)` and, where `HEAD` holds the file (`git_tracked` → `committed_bytes`), rewrites it to those bytes through `replace_file`."
   **Must hold:** Where `HEAD` holds the summary, `put_back_summary` puts its `HEAD` bytes back whether or not the unstage succeeds, and reports a failed unstage only after that.
   **Class:** Wrong behaviour
   **Failure:** If the engine session runs `put-back` after a refused commit while `.git/index.lock` exists or cannot be created, then the function raises before rewriting the file, the tracked summary stays modified after `R5` is ticked, and the next round's launch in that checkout parks on it.
   **Fix:** In `task_9_plan.md`, in the `render/put_back.py` sub-bullet, state the order: read `HEAD`'s bytes, rewrite the file to them through `replace_file` where `HEAD` holds it, then unstage, and raise the `RecordError` for a failed unstage last. In the `test_put_back.py` sub-bullet, add the case with a planted `.git/index.lock` over a modified, staged, committed summary: the call is a `RecordError` and the file holds its `HEAD` bytes.

## Should Fix
1. **The scope register misses sites the plan changes or makes stale** — story index (`feat_user_review_run_summary_story_plan.md`), `## Scope register`. D1, D2 and D3 were re-run, and every site they reach has a row. No entry reaches these:
   - `plugin/commands/branch-start-user-review-fix-autonomous.md` → step 5, **Tree-state precondition.**, and step 7's list of overrides (Task 14 edits both);
   - `devscene-flow-host/README.md` → the `host` and `records` rows of `## The layers`, and the round digest's **What an interrupted drive left.** (Task 3 edits them; row 8 gives the file `no-change` for other passages only);
   - `devscene-flow-host/README.md` → the `records` bullet, *"reads the `## Survey — task` section of the docs target list"* and *"`round_unit_commits` the `User review finding` and `Test fix` unit commits"*. Task 2 and Task 1 make these two sentences incomplete, and no task edits them. Task 3 owns this README, so its README bullet is the place.

   A wider D2 that reaches them adds: `-e "Tree-state precondition" -e "the improvement-observations intake (Override I)" -e "What an interrupted drive left" -e "Survey — task" -e "round_unit_commits" -e "The repository's records read into plain values" -e "the harness's rules over them"`. It also reaches other passages that take `no-change` rows, `plugin/commands/branch-start-plan-autonomous.md` among them.
2. **`put-back` cannot unstage in a GitHub job, and no task says so** — `task_9_plan.md`, `task_17_plan.md`. The session runs `run-summary.sh` inside the sandbox, where a job's checkout refuses `.git/index.lock` (row CS6), so the verb exits `2` there after an exit 4. Nothing parks, because the job's checkout is discarded. The improvement-observations step clears the index by issuing the wrapper call again without `--flip`, which runs outside the sandbox. State the limit in the docstring's *"Deliberately not covered"* list or in Task 17's decision record.
3. **The unstage runs with the repository's hooks on** — `task_9_plan.md`. `host/docs_files.py` → `unstage` passes `-c core.hooksPath=/dev/null` for the same reset. The plan's `run_git` arguments omit it.
4. **The new launch exception is not in the adopter's document** — `task_16_plan.md`. After Task 3, a person's own edit of the summary made while `R5c` is resolved and `R5` is open no longer parks the launch and is committed with the round. `docs/watcher.md` states the same cost for the digest. Task 16 already edits that file and could add one sentence for the summary.

## Nice to Have
1. `feat_user_review_run_summary_story_plan.md`, `Top risks:`: *"Task 9's `put-back` verb"* names a task's own symbol. *"which Tasks 9 and 13 close"* says the same at story level.
2. `task_8_plan.md`: the UI-test plan forms cover a written, unchanged and absent plan. Say that `NotEnabled` uses the shared wording there too.
