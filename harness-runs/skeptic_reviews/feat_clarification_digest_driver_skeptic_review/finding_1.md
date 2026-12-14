### 1. A digest commit that stays ref-locked leaves the refused digest staged

**File:** `devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py` (`ClarificationDigestFunctions._not_committed`, `_put_back_committed`) — "await asyncio.to_thread(self._put_back_committed)"
**Class:** Wrong behaviour
**Failure:** If the commit wrapper exits `4` on all three of `_commit_file`'s attempts for a digest already tracked at `HEAD`, then `_put_back_committed` restores only the working file, the refused digest stays staged, and `refresh-branch.sh` refuses the run copy with `uncommitted tracked changes`.

**The problem.** The module's docstring says a refused digest "goes back to its bytes at `HEAD`, because `refresh-branch.sh` refuses a dirty tracked file". That holds for exits `1` and `2`, which stage nothing. Exit `4` is different: `commit-on-branch.sh` says "no commit made, and the given paths are left staged", and `cli/templates/scripts/lib/harness-run-lib.sh` → `hr_commit_paths_var` writes the new digest into the run copy's index before it returns `4`.

`commit_artifact_retrying` raises `CommitRefLockError` after its third exit `4`. `_not_committed` then replaces the working file only. The graph goes on to `tick`, whose `ledger-flip` commit stages the ledger alone, so once the lock clears `Dc` is ticked and nothing ever cleans the index. A digest is tracked at `HEAD` when an earlier run or drive of the branch committed one.

The policy already names this case. `plugin/instructions/improvement_observations_instructions.md` → `## Commit mechanics` says that on a later write whose path was left staged, the writer must revert "**and then issue the same call a second time** to re-stage the reverted path", without `--flip`. `plugin/instructions/clarification_digest_instructions.md` → `## Commit mechanics` applies that duty to the digest. The driver does the first half only.

**Proof.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_digest_probe.py` ran the real `write` and `commit` functions over a git repository with a tracked digest and a stub wrapper that stages the digest and exits `4`. Afterwards:

- `git status --porcelain` printed `MM state/clarification_digests/feat_x.md`.
- `git diff --quiet` and `git diff-index --cached --quiet HEAD --` both exited `1`. Those are the two checks `refresh-branch.sh` makes before its refusal.

That the real wrapper stages on exit `4`, and the refusal of `refresh-branch.sh` itself, were confirmed by reading those scripts, not by running them.

`test_a_refused_commit_puts_a_tracked_digest_back` does not catch this, because it plants exit `1` and its stub wrapper stages nothing.

**Fix:** after putting a tracked digest back, re-stage it with one call that carries no `--flip` and no `--push`. The file then matches the tip, so the wrapper answers exit `3` and syncs the index.

1. In `clarification_digest_step.py`, import `CommitRefLockError` and `commit_artifact` from `devscene_flow_host.host.commit_points`.

2. In `_commit`, replace the `except` body's return with:

   ```python
   return await self._not_committed(
       str(error), left_staged=isinstance(error, CommitRefLockError)
   )
   ```

3. Change `_not_committed`'s signature to `async def _not_committed(self, cause: str, *, left_staged: bool = False) -> Completed:`, and its `try` body to:

   ```python
   put_back = await asyncio.to_thread(self._put_back_committed)
   if put_back and left_staged:
       # Exit 4 left the refused bytes staged; this call answers exit 3 and syncs the index.
       await commit_artifact(
           commit_wrapper_path(self._main_repo),
           self._repo_root,
           CLARIFICATION_DIGEST_ARTIFACT,
           push=False,
       )
   ```

   Keep the existing `except Exception` arm, so a failed re-stage is `NOT_PUT_BACK_LINE` and changes no outcome.

4. Make `_put_back_committed` return whether it put the file back:

   ```python
   def _put_back_committed(self) -> bool:
       committed = committed_bytes(self._repo_root, self._rel)
       if committed is None:
           return False
       replace_file(self._repo_root / self._rel, committed)
       return True
   ```

5. In the module docstring's `commit_clarification_digest` bullet, after "an untracked one stays.", add: "After a ref lock, which leaves the refused digest staged, one more wrapper call with no flip and no push stages the restored bytes; a digest `HEAD` does not hold stays staged, since no wrapper call can clear it."

6. In `devscene-flow-host/tests/test_clarification_digest_step.py`, beside `test_a_refused_commit_puts_a_tracked_digest_back`, add:

   ```python
   def test_a_lasting_ref_lock_puts_a_tracked_digest_back_and_stages_it_again(
       tmp_path: Path,
   ) -> None:
       locked = (4, "error: a ref lock is held\n")
       run = _Run(tmp_path, [locked, locked, locked, (3, "error: nothing to commit\n")])
       run.plant_digest("# Digest\n", committed=True)
       run.plant_digest(f"# Digest\n\n{_DIGEST}", committed=False)
       assert run.commit() == Completed("not_committed")
       restage = f"--repo {run.worktree} --artifact clarification-digest"
       assert run.wrapper_calls == [run.commit_call] * 3 + [restage]
       assert run.text == "# Digest\n"


   def test_a_lasting_ref_lock_on_an_untracked_digest_makes_no_further_call(tmp_path: Path) -> None:
       run = _Run(tmp_path, [(4, "error: a ref lock is held\n")] * 3)
       run.plant_digest(_DIGEST, committed=False)
       assert run.commit() == Completed("not_committed")
       assert run.wrapper_calls == [run.commit_call] * 3
       assert run.text == _DIGEST
   ```

**Fix probe:** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_restage_probe.py` applied steps 2 to 4 in memory against a stub that stages on every call. The wrapper was called three times with `--flip Dc --push`, then once without either, and `git status --porcelain` was empty. The two new tests, the lint and the typecheck were not run.

**Deviations from plan:** Step 3's comment is one character over the 100-column lint limit at its indentation; written as "this call exits 3 and syncs the index".
