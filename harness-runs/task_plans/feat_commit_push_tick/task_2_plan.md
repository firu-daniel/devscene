### Task 2 — Share the send-set helper and add `--hold-workflows` to `push-branch.sh`

**Goal:** Let the planning driver's push node find out that a push would change a `.github/workflows/` path, and keep the commit local, before the guard refuses it. The guard, its push-refusal record and the watcher's failure on that record stay exactly as they are for every other caller (decided 2026-12-01). Factor the send set and the workflow match into one library helper, so the refusal and the hold cannot drift apart.

**Where this task stops.** This task changes the **template** copies. `scripts/push-branch.sh` and `scripts/lib/harness-run-lib.sh` are **Task 14's** copies. The wrapper's `pushed:` classification is **Task 1's**. It already reads the refusal line this task keeps unchanged, `push-branch.sh: refusing to push: <reason naming "commits to send">`. The Python push callable that passes `--hold-workflows` and reads the hold lines is **Task 9's**. The pre-check matches `.github/workflows/` only (decided: the sandbox already refuses writes to the protected set), so `hr_run_surface_check_var`'s protected set is not consulted.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`: the new `hr_send_surface_var`.
- `cli/templates/scripts/push-branch.sh`: calls the helper in place of `first_workflow_path` and its own `rev-list`, and gains `--hold-workflows`. Its header and REPRO block are updated.
- `cli/test/push-branch-hold.test.mjs` (new).

**Work:**

- [ ] `harness-run-lib.sh`: add `hr_send_surface_var <main_top> <branch> <remote>`. It runs from the main checkout with the pinned hooks path, as push-branch.sh's calls do, and leaves the sourcing shell's options untouched.
  - It sets `HR_SEND_COMMITS`: the `rev-list refs/heads/<branch> --not refs/remotes/<remote>/<branch>` list, or `--not --remotes=<remote>` when that ref does not resolve.
  - It sets `HR_SEND_WORKFLOW_PATHS`: every distinct path those commits change at the root under `HR_REMOTE_WORKFLOWS_DIR`, `%q`-quoted, one per line, in first-seen order, from today's `log --name-only --no-renames -m --first-parent -z` call.
  - It returns 0 when both are known (either may be empty), 1 when the commits could not be listed, and 2 when the paths could not be listed.
  - Document it under the header's function list with the mirror note `HR_REMOTE_WORKFLOWS_DIR` already carries.
- [ ] `push-branch.sh`: replace the inline `first_workflow_path` function and the `rev-list` with `hr_send_surface_var`.
  - Keep the order: the credential scan over `HR_SEND_COMMITS` first, then the workflow match.
  - Keep every existing line's text, the `the first such path:` line naming the first entry of `HR_SEND_WORKFLOW_PATHS`, and the `hr_push_refusal_record` call unchanged. That is what keeps `cli/test/push-branch-credential-scan.test.mjs` and `cli/test/watcher-push-refusal.test.mjs` passing untouched.
- [ ] `push-branch.sh`: add `--hold-workflows`, accepted only as the first argument, before the optional `<repo-dir>`.
  - With it, a send set that carries no credential but changes a workflow path prints:
    - `push-branch.sh: holding the push: the commits to send change a file under .github/workflows/; nothing was pushed — push them by hand in a supervised session`;
    - then one `push-branch.sh: held workflow path: <path>` line per `HR_SEND_WORKFLOW_PATHS` entry.
  - It writes **no** push-refusal record, pushes nothing and exits 0.
  - A credential hit or a failed scan still refuses and records, with or without the flag.
  - Header: add a `--hold-workflows` paragraph under NO UNATTENDED PUSH CHANGES A WORKFLOW FILE. It names its one caller, the flow host's push node, says the hold keeps the guard's purpose (nothing reaches the remote) while leaving the run to park rather than fail, and says a hand push clears it, because a pushed commit "is no longer among the commits to send".
  - Header: add a `CALLERS THAT CLASSIFY ITS LINES` paragraph naming `commit-on-branch.sh` → `fe_push` and `devscene-flow-host/src/devscene_flow_host/host/push_points.py`. Both match these line shapes, so this header owns them.
- [ ] `push-branch-hold.test.mjs`: its header states the rule. Against a throwaway fixture with a bare remote:
  - a commit changing `.github/workflows/x.yml` with `--hold-workflows` prints the hold line and one `held workflow path:` line, leaves the remote ref unmoved and writes no file under `.git/harness-push-refusals/`;
  - the same commit without the flag still prints the `refusing to push:` line and writes the record;
  - a commit changing two workflow paths lists both;
  - a nested `docs/.github/workflows/y.yml` is pushed normally;
  - after a hand push of the held commit, the same `--hold-workflows` call pushes the next ordinary commit.

**Verification:**

- `npm test --workspace cli -- test/push-branch-hold.test.mjs` passes.
- `grep -n 'first_workflow_path' cli/templates/scripts/push-branch.sh` finds nothing, and `grep -n 'rev-list' cli/templates/scripts/push-branch.sh` finds no send-set listing outside the helper call: the two callers share one helper.
- Without the flag, every line push-branch.sh prints is byte-identical to the pre-change script for the same fixture.
