`fix_branch_status_remote_artifacts` makes `/devscene:branch-status <branch>` report a run that executes on GitHub as fully as a local one — its phase, its open and resolved review findings, its documented blocks and its statistics — from what the run has already committed and pushed on its branch.

## Why

- **A remote run's focused digest is nearly empty.** Step 5's *"Points needing your attention / recorded deviations"* reads review, plan and statistics files under the record's `worktree`. For a remote record that is the run copy, and a sync restores only clarifications, the pause file and planning drafts into it. Every review directory there is empty, so the section says nothing even for a completed run.
- **The phase comes from a log that may never arrive.** Step 4 reads `<branch>.remote.log`, which exists only after a sync. Nothing syncs until the maintainer answers, resumes, pauses or starts a user review, so a remote run nobody has touched shows "no remote log synced yet" and no phase.
- **The "has it reached review" test uses a stale status.** A remote record's `status` is the last-synced one, so step 5 may skip a run that has in fact finished review on GitHub.
- **The files are already there.** A run commits and pushes its review indexes, test fix plans, user reviews, flow-progress ledger, branch statistics and run analytics on its branch as it goes. Step 4's run-analytics read already uses `git show origin/<branch>:…` for exactly this reason.

## Leads

_Starting points, not requirements. The planning session decides what holds._

- **A Remote record arm for step 5**, shaped like step 4's run-analytics arm: list each review directory with `git ls-tree` on `origin/<branch>` and read the matching files with `git show origin/<branch>:<path>`, with any trailing `/` stripped from `<state_dir>`. The **No local record** arm (a run started on GitHub with no registry record) may be able to use the same reads when the branch is on origin. Check whether that holds.
- **The ledger as the phase and reached-review source.** The committed flow-progress ledger on `origin/<branch>` may answer both "which phase is it in" (its first `[ ]` entry) and "has it reached review" (`Bg` / `D` ticked) better than the synced status or the log tail. Check whether this also helps a local run whose log tail has rolled past the phase line.
- **Freshness.** Every `origin/<branch>` read is as of the main checkout's last fetch. Possible ways: one `git fetch origin <branch>` (it updates refs only, but the command currently states it writes nothing), or print how old the remote-tracking ref is and say a fetch refreshes it. The maintainer has no preference yet; planning weighs the read-only contract.
- **What stays bundle-only.** Watcher-side events (park loop, usage pause, stall restarts) and the job's `run.log` are not on the branch. `remote-run.sh status` already reports the run's state. Check whether anything step 5 lists depends on them.
- **An absent remote-tracking ref** (never fetched, or the branch deleted after merge) should be reported as unavailable, the way step 5 already handles a removed worktree.
- **Overlap with `feat_run_summary_file`** (the issue *plugin feat_run_summary_file*, not yet built). That work adds a per-run summary file whose owed-before/after-merge sections may later replace step 5's text scan for `BLOCKED` / `deferred` / `assumption`. It would not replace the review-finding counts or the statistics. This branch should not wait for it, and should not invent that file.

## Depends on

Nothing.

