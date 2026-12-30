### Task 3 — Push the run's waiting commits before the summary is written

**Goal:** The summary no longer lists a commit of the run's own as unpushed when the run pushes it with, or right after, the summary. Commits that stay off the remote are still listed.

**Today.** A question answered at the summary's step leaves the run's record of the answer as a local commit. `write_run_summary` then counts `origin/<branch>..HEAD`, writes `1 not on the remote`, and the summary's own commit pushes both a moment later.

**The decision.** The flow host pushes what is waiting just before it runs `run-summary.sh`. The count is then true as written: `none` after a push that landed, and the real number after a push that was held, refused or failed. The summary's reader and its wording do not change. The summary's own commit cannot be in the count, since it does not exist yet.

**Best effort.** This push decides nothing. Whatever it answers or raises, the summary is still written, no outcome changes, no question is asked and no line is narrated. The push after the summary's commit reports a held or failed push, as it does today (`host/entry_ticks.py` → `report_push`). Only `asyncio.CancelledError` propagates.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`
- `devscene-flow-host/src/devscene_flow_host/host/push_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_step.py`
- `devscene-flow-host/src/devscene_flow_host/host/catalog_summary.py`
- `devscene-flow-host/README.md`
- `devscene-flow-host/tests/test_git_tracked.py`
- `devscene-flow-host/tests/test_push_points.py`
- `devscene-flow-host/tests/test_run_complete_step.py`
- `devscene-flow-host/tests/test_catalog_summary.py`

**Work:**

- [ ] `git_tracked.py`: add `has_unpushed_commits(repo_root: Path) -> bool`, over the commit selection `unpushed_workflow_paths` makes: the commits not in `refs/remotes/origin/<branch>`, or in no `origin` ref when that one is absent; `False` with no `origin` ref at all and on a detached `HEAD`. Move that selection into one private function both use. Add the name to the docstring's list of readers that run outside the sandbox.
- [ ] `push_points.py`: add `async def push_waiting_commits(main_repo: Path, worktree: Path) -> None`. It asks `has_unpushed_commits` off the event loop and, only when that holds, runs `push_branch(push_script_path(main_repo), worktree)` and drops the result. Every `Exception` ends it quietly. The docstring says why: the caller's next push reports the same trouble.
- [ ] `run_complete_step.py` → `_write` and `catalog_summary.py` → `write`: await it right before `write_summary`. In `catalog_summary.py` that is after `_owed`, so a section that is not owed makes no push. State it in each module's rule.
- [ ] `devscene-flow-host/README.md`: where the held push's `unpushed_workflow_paths` and `held_push_paths` are described, say that the summary's step first pushes the commits still waiting, so that the summary counts only those that stay local, and that this push parks nothing.
- [ ] Tests. `test_git_tracked.py`: each case of the reader. `test_push_points.py`: no call with nothing waiting, one call with a commit waiting, and no exception for a held, refused, gone and failed answer and for a missing script. `test_run_complete_step.py`: over a planted `origin/feat_x` one commit behind, the push script runs before `run-summary.sh`, for the task run and for a round, by the order the two fakes log; a refused push still gives `written`; with the ref at `HEAD` no push runs. `test_catalog_summary.py`: the order, and no push for a section that is not owed.

**Verification:**

- The four test files pass. The order cases fail without the call in `_write` and in `write`.
- With a fake push script that moves `refs/remotes/origin/feat_x` to `HEAD`, a fake `run-summary.sh` that logs `git rev-list --count origin/feat_x..HEAD` logs `0`; with one that answers `holding the push:` it logs the number still waiting.
- `bash scripts/python-service.sh --package devscene-flow-host lint` reports nothing.
