# Review plan meta-review — iteration 0

## Should Fix
1. **The fix re-stages only when the last error is a ref lock** — refers to review finding #1, `finding_1.md`, fix step 2.
   Step 2 sets `left_staged` from the error `commit_artifact_retrying` finally raises. An exit `4` on an earlier attempt already stages the refused digest. If a later attempt then ends in another refusal, the final error is a plain `CommitPointError`, `left_staged` is `False`, and the digest stays staged.

   **Probe:** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_restage_probe.py` applied the finding's steps 1 to 4 to a temporary copy of the package and ran it against the real `commit-on-branch.sh` with a planted ref lock:
   - Without the fix, three exits `4` left `MM` on the digest, so the finding holds against the real wrapper.
   - With the fix, the fourth call answered exit `3` and the digest's status was empty.
   - With the fix, a real exit `4` followed by a planted exit `1` still left `MM`.
   - The step's suite with the two proposed tests added passed (30 tests). Lint and typecheck were not run.

   This is not a Must Fix because the exit `1` was planted: no real sequence of exit `4` then another refusal was reproduced. The fix is correct for the lasting lock the finding describes.
   **Fix:** in `finding_1.md`, make the re-stage depend on whether any attempt exited `4`, or on whether the digest's index entry still differs from `HEAD` after the put-back, and add a test with exit `4` then exit `1`.
