### Task 1 — Refresh a stale remote ref before judging a push, and name the workflow files in the refusal

**Goal:** `push-branch.sh` stops holding or refusing commits that are already on the remote, and its workflow refusal names the files that caused it.

**Why the refresh is needed.** The commits to send are listed against the main checkout's `refs/remotes/<remote>/<branch>`. A person who pushes held commits by hand from the run's own copy (a clone) moves the clone's ref and the remote, never the main checkout's. Without a refresh the next push still counts those commits, and an answered run is held for ever.

**Where this task stops.** The guard is not softened: a commit that is not on the remote and changes a file under the root `.github/workflows/` is still never pushed. `commit-on-branch.sh` is Task 2's, the watcher and `lib/harness-run-lib.sh` are Task 3's, and the copies under `scripts/` are Task 13's.

### Targets

- `cli/templates/scripts/push-branch.sh`
- `cli/templates/github/workflows/devscene-run.yml` — its header comment only
- `cli/src/remote/githubActions.ts` — its header comment only
- `cli/test/push-branch-hold.test.mjs`
- `cli/test/push-branch-credential-scan.test.mjs`

**Work:**

- [ ] `push-branch.sh`, right after the `hr_send_surface_var` call: when it answered `0` and `HR_SEND_WORKFLOW_PATHS` is not empty, fetch the branch's own ref once and call `hr_send_surface_var` again, so the credential scan and the workflow match both read the refreshed set. The fetch is `git -C "$main_top" -c core.hooksPath="$pinned" -c submodule.recurse=false fetch --quiet --no-tags --no-recurse-submodules "$remote" "+refs/heads/$branch:refs/remotes/$remote/$branch"`, its output discarded. A failed fetch prints one line, `push-branch.sh: could not refresh <remote>/<branch> before judging the workflow files; using the last known state`, and the first answer stands. With no workflow path in the first answer, no fetch runs and nothing changes. An emptied send set goes on to the ordinary push, which reports `pushed <branch> to <remote>` and mirrors the ref into the clone as it does today.
- [ ] `push-branch.sh`, the workflow refusal: append `; changed: <paths>` to the existing `send_refusal` sentence, leaving the sentence before it byte for byte as it is. `<paths>` is `HR_SEND_WORKFLOW_PATHS`, already `%q`-quoted one per line, joined with `, `; past ten paths, the first ten and `, and <n> more`. The same text goes into the push-refusal record, which takes one line. Remove `send_first_path` and the `the first such path:` line. The `holding the push:` and `held workflow path:` lines do not change.
- [ ] The script's header: **NO UNATTENDED PUSH CHANGES A WORKFLOW FILE** states the refresh, that the record names the paths, and that the commit wrapper's `--hold-workflows`, the flow host's push and the watcher's analytics push are the hold's callers, in place of *"Its one caller is the flow host's push node"*. Correct the `workflow edit` reproduction line. Keep the header's title byte for byte.
- [ ] Two header comments, no code or YAML changed. `cli/src/remote/githubActions.ts`, the **Shell, YAML and Python mirrors that must agree byte for byte.** paragraph: the file that mirrors `WORKFLOWS_DIR` as `WORKFLOWS_DIRECTORY` becomes `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, in place of `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py`, for the flow host's read of unpushed workflow files and the end-of-run step's put-back of workflow files. Task 5 makes the matching move of the constant. `devscene-run.yml`, the `A WORKFLOW-FILE CHANGE CANNOT BE PUSHED FROM THIS WORKFLOW` comment: it says the guard refuses in a local run and in a job alike and fails the run. Restate it: no unattended push sends such a commit; a local run parks for a person to push it; in this job the push is refused and the watcher fails the run, its reason naming the files.
- [ ] Tests. In `push-branch-hold.test.mjs`: with the held commit pushed by hand and `refs/remotes/origin/feat_x` then set back to its old commit with `git update-ref`, `--hold-workflows` prints no hold, reports `pushed feat_x to origin` and leaves the ref at the remote's tip; the same with one more ordinary commit, which lands; with the workflow commit not on the remote and the remote's URL unreachable, the push is still held and the refresh line printed. In `push-branch-credential-scan.test.mjs`: `assertWorkflowRefused` expects the record and the refusal line to end `; changed: .github/workflows/ci.yml` and no longer expects the removed line; add one case with eleven changed workflow files ending `, and 1 more`.

**Verification:**

- `npm test --workspace cli -- test/push-branch-hold.test.mjs` and `npm test --workspace cli -- test/push-branch-credential-scan.test.mjs` pass.
- Every new hold and refusal case is graded on the bare remote's ref and the record directory, not on the exit status, which is always 0.
- The header of `cli/src/remote/githubActions.ts` names `records/git_tracked.py` as the `WORKFLOWS_DIRECTORY` mirror and no longer names `host/end_of_run_step.py`.
- A send set carrying both a credential and a workflow file is still refused with the credential reason, and its line names no workflow file.
