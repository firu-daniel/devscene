# Review plan meta-review — iteration 1

## Should Fix
1. **The fix leaves the flow host's README describing the old rule** — refers to review finding #1, `finding_1.md`.
   Step 1 updates the module docstring and step 5 updates `docs/cli.md`, but no step covers `devscene-flow-host/README.md`. Its bullet that opens "`check_tree` runs last, after `commit_marked`" says: "the branch's observations file and run reports record are left out, since the drive commits both when it ends". Once the fix lands, that is false for a round typed in a terminal, where an observations file holding the user's edit is named and parks the round. The sentence only describes the code and no step in it fails, so this is not a Must Fix.
   **Fix:** in `finding_1.md`, add the README to `**Files:**` and a fix step for it: in that bullet, say that in a round typed in a terminal the observations file is left out only while it holds no edit of the user's (`host/observations.py` → `users_edit`). The run reports record stays left out in every case. The layer tag `devscene-flow-host, general` already covers the file.
