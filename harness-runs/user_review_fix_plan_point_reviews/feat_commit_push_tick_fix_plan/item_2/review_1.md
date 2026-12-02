# general review — 2. A commit-wrapper call killed between the tick and the commit leaves the tick on disk uncommitted — iteration 1

## Nice to Have
1. **A superseded deviation bullet still says the self-adopted wrapper lags the template** — `harness-runs/user_reviews/feat_commit_push_tick_fix_plan/finding_2.md` (`**Deviations from plan:**`) — "so it now lags the template by this change only"
   The third bullet records that step 4 was not done and that `scripts/commit-on-branch.sh` "now lags the template". The fifth bullet then records that step 4 was done, and the working tree confirms it: `git diff HEAD` shows the same post-image blob `1b747f75` for both `cli/templates/scripts/commit-on-branch.sh` and `scripts/commit-on-branch.sh`, and the self-adopted copy keeps mode `100755`. A reader who stops at the third bullet gets the opposite of the current state. (I could not run `cmp` because the permission mode refused that command. The identity claim rests on the blob ids in `git diff HEAD`, which I read.)
   **Fix:** Append to the third bullet: "Superseded: done in the later `general` dispatch below." Alternatively, cut its last sentence.
