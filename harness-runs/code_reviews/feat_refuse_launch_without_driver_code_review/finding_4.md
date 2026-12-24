### 4. Two texts say a refused launch always continues where the run stood

**File:** `plugin/commands/branch-status.md`, step 6 — "which continues where the run stood"; `cli/templates/scripts/README.md` — "starts a local run again where it stood"

A fresh launch can be refused before the run has done anything. `/devscene:branch-resume` then starts it from its beginning (`cli/templates/scripts/autonomous-watcher.sh` → `resume_paused_run`, the refused-launch arm with an empty `resume_kind`). `plugin/commands/branch-resume.md` and `docs/watcher.md` say so. These two texts name only the other case, so `/devscene:branch-status` tells the user that a run which never started will continue where it stood. The step they give still works.

**Fix:**

- In `plugin/commands/branch-status.md`, step 6, replace "which continues where the run stood." with "which continues where the run stood, or starts from its beginning when it had not started."
- In `cli/templates/scripts/README.md`, replace "`/devscene:branch-resume <branch>` starts a local run again where it stood." with "`/devscene:branch-resume <branch>` starts a local run again, where it stood or from its beginning when it had not started."

Leave `scripts/README.md`, the self-adopted copy, as it is: the story plan re-renders it after the merge.
