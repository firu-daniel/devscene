### 1. After a hand push from the run copy, the resumed run never checks the remote, and a later push can fail the run

**File:** `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` (`_drive`) — "_extend(consumed, answered_held_push(worktree, state_dir, branch))"; and `devscene-flow-host/src/devscene_flow_host/host/held_push.py` (`held_push_paths`) — "if not local:"
**Class:** Wrong behaviour
**Failure:** If the operator pushes the held commits from the run copy and answers, and the remote cannot be reached when the resumed run makes its next commit with `--push`, then `push-branch.sh` refuses that push over the workflow file already on the remote, records the refusal, and the watcher marks the run `failed`.

**Problem.** The question tells the operator to push "from the run's working copy or the main checkout". A push from the run copy, a clone, moves the clone's `refs/remotes/origin/<branch>` and the remote. It does not move the main checkout's ref.

On the resume, `held_push_paths` reads `unpushed_workflow_paths(worktree)` from the clone, gets `()`, and makes no push call. So nothing refreshes the main checkout's ref, although the question, `devscene-flow-host/README.md` (**How the run goes on.**) and `docs/watcher.md` all say the run checks the remote.

`commit_artifact` reads the same clone ref, so it leaves out `--hold-workflows`. A row that makes no publish of its own, such as the statistics, observations, digest or run-complete row, therefore starts with a plain push. `push-branch.sh` judges it by the main checkout's stale ref, finds the workflow file and tries to refresh. When that fetch fails, it refuses and records.

The task prompt keeps a push that fails for the network non-fatal, and requires an answered run to continue after the hand push.

**Confirmed.** `bash scripts/scratch-run.sh harness-runs/scratch/stale_ref_probe.mjs` ran the shipped `push-branch.sh` without the flag, over a stale tracking ref, a workflow commit already on the remote, one ordinary commit on top and an unreachable remote. It printed `could not refresh origin/feat_x before judging the workflow files; using the last known state`, then `refusing to push: the commits to send change a file under .github/workflows/`, and left one refusal record. The part before it, that the resumed drive makes no push call and omits the flag, was confirmed by reading the two functions named above and `commit_points.py` → `_workflow_unpushed`.

**Fix.** Make one confirming push call at the drive's start whenever that start consumes an answered held push, whatever the run copy's ref says. The call carries `--hold-workflows`, so it refreshes the main checkout's ref. When the remote cannot be reached and that ref is still stale, the push is held and the run asks again instead of failing later.

1. In `host/held_push.py`, give `held_push_paths` a keyword parameter and use it in the early return:

   ```python
   async def held_push_paths(
       main_repo: Path,
       worktree: Path,
       narrate: Callable[[str], None],
       *,
       confirm: bool = False,
   ) -> tuple[str, ...]:
       local = await asyncio.to_thread(unpushed_workflow_paths, worktree)
       if not local and not confirm:
           return ()
   ```

   The rest of the function stays as it is. In the module docstring's first bullet, state that with `confirm` the push call is made even when no local path is found, because a push by hand from the run copy leaves the main checkout's ref stale.

2. In `host/engine_run.py`, pass it from the start check only:

   ```python
   if not questions:
       answered = answered_held_push(worktree, state_dir, branch)
       _extend(consumed, answered)
       await _raise_on_held_push(request, confirm=bool(answered))
   ```

   ```python
   async def _raise_on_held_push(request: EngineRequest, *, confirm: bool = False) -> None:
       narrate = request.narrator(DRIVE_NARRATION)
       paths = await held_push_paths(
           request.main_repo, request.worktree, narrate, confirm=confirm
       )
       if paths:
           raise HeldPushError(paths)
   ```

   Add the same fact to step 2 of the module docstring, at "`answered_held_push` joins `consumed`". The other two calls of `_raise_on_held_push` and the two in `commands/run_driver.py` keep the default.

3. In `devscene-flow-host/README.md` → **A held push.**, bullet **How it is found.**, change "With none, `held_push_paths` (`host/held_push.py`) makes no push call" so that it excepts the start of a drive that consumes an answered held push, which always makes the call.

4. Tests:
   - `tests/test_held_push.py`: with no unpushed workflow file in the run copy and `confirm=True`, the push script is called once. A `pushed` answer returns `()`, and a held answer returns the paths the script lists.
   - `tests/test_engine_held_push.py` → `test_an_answer_is_consumed_once_the_push_is_through_and_the_drive_goes_on`: its planted script always holds, so after `land_by_hand()` set its output with `set_push_stdout` to `push-branch.sh: pushed feat_x to origin`, and assert that `drive.pushes()` is exactly one `push-branch.sh --hold-workflows <root>` call.
   - `tests/test_engine_held_push.py`: add a case with an answered held push, `land_by_hand()` and the script still holding. The drive parks, runs no row and writes `question_2.md`.
