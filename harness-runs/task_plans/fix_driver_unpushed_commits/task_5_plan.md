### Task 5 — Read unpushed workflow paths and hold a commit's push in a local run only

**Goal:** the flow host can tell from local refs that unpushed commits change a workflow file, holds the pushes it makes for them in a local run, and leaves them to be refused in a GitHub job.

**Depends on:** Task 1 and Task 2. The contracts used here:
- `bash push-branch.sh [--hold-workflows] <worktree>`: with the flag, a send set changing a workflow file prints `holding the push: …` and one `held workflow path:` line per file; without it, the push is refused with a `refusing to push: … commits to send …` line and a push-refusal record, on which the watcher fails the run.
- `bash commit-on-branch.sh … --push --hold-workflows`: answers `pushed: held` in its return block, or after `error: nothing to commit` on exit 3.
- Task 1 owns the header of `cli/src/remote/githubActions.ts`, which declares the Python mirrors of `WORKFLOWS_DIR`. It already names `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` as the file holding `WORKFLOWS_DIRECTORY`; this task makes the move that header describes.

**Where this task stops.** Nothing here parks or raises: `commit_artifact` returns `pushed == "held"` as it returns any other value. Task 6 builds the check and the park, Tasks 7 to 9 use them.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_control.py`
- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/push_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` — the constant's import only
- `devscene-flow-host/tests/test_git_tracked.py`, `devscene-flow-host/tests/test_push_points.py`, `devscene-flow-host/tests/test_commit_points.py`

**Work:**

- [ ] `records/git_tracked.py`: add `WORKFLOWS_DIRECTORY: Final = ".github/workflows"`, moved here from `end_of_run_step.py` with its mirror comment, which imports it from now on. Add `unpushed_workflow_paths(repo_root: Path) -> tuple[str, ...]`: the distinct paths under that root directory changed by commits of the checked-out branch that the remote is not known to hold, in first-seen order. Exclude `refs/remotes/origin/<branch>` when it resolves, else every `refs/remotes/origin/*` ref; with no `origin` ref at all, or a detached `HEAD`, it is `()`. Count a rename's two sides, and a merge against its first parent, as `push-branch.sh` does (`git log --format= --name-only --no-renames -m --first-parent --no-walk=unsorted -z --stdin` over a `rev-list`). It makes no network call and runs through `_inert_git`; pass `--no-ext-diff --no-textconv` to the `log`. State the reader and the commands it adds in the module docstring.
- [ ] `host/run_control.py`: move `JOB_MODE_ENV = "HARNESS_JOB_MODE"` here from `loop_run.py` and add `in_job(environ: Mapping[str, str] | None = None) -> bool`, true when that name is exactly `1`, reading `os.environ` at call time when none is given. `loop_run.py` → `start_fix_drive` uses `in_job(environ)`.
- [ ] `host/push_points.py` → `push_branch`: pass `HOLD_FLAG` unless `in_job()`. In a job the argument vector is `bash <script> <worktree>`, so a workflow change reads back as `refused`. The signature does not change.
- [ ] `host/commit_points.py` → `commit_artifact`: with `push` true, outside a job, and only when `unpushed_workflow_paths(worktree)` is not empty before the commit, add `--hold-workflows` after `--push`. A `RecordError` or `OSError` of that read adds nothing, so the plain push keeps the guard's refusal. Every other argument vector stays byte for byte as it is, which the many suites asserting `… --push` rely on. `_run_wrapper` already returns `pushed` on exit 3 from the block. Update both modules' docstrings, with `held` among the `pushed:` values.
- [ ] Tests, each repository planted under `tmp_path`. Reader: an unpushed workflow commit; one already at `origin/<branch>`; a rename out of the directory; a nested `docs/.github/workflows/` file, not counted; a branch with no `origin/<branch>` but other `origin` refs; no `origin` ref; a detached `HEAD`. `push_branch`: the flag outside a job, none with `HARNESS_JOB_MODE=1`. `commit_artifact`: the flag only with an unpushed workflow commit, none in a job, none in a directory that is not a repository, and `pushed: held` read on exit 0 and on exit 3.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_git_tracked.py`, and the same for `tests/test_push_points.py` and `tests/test_commit_points.py`, pass.
- `git grep -n "HARNESS_JOB_MODE" -- devscene-flow-host/src` names one constant definition, in `host/run_control.py`; any other hit is prose.
- `git grep -n "^WORKFLOWS_DIRECTORY" -- devscene-flow-host/src` names one definition, in `records/git_tracked.py`, the file the header of `cli/src/remote/githubActions.ts` declares.
- The existing cases of `tests/test_commit_points.py` that assert a call ending `--push` pass unedited.

**Deviations from plan:**

- `HOLD_FLAG` moved from `host/push_points.py` to `host/commit_points.py`, and `push_points.py` imports it: both modules now pass the flag, and `push_points.py` already imports `commit_points.py`, so the other direction would be an import cycle.
- The reader's `git log` also carries `--no-show-signature`: with `log.showSignature` set in the run copy's `.git/config`, `git log` runs the configured `gpg.program`, which `_inert_git`'s readers must not do. A test plants such a program and shows it never runs.
