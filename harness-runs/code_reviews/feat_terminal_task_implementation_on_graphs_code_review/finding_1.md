### 1. A task redone after a commit with no work loses what its implementer recorded, only in a typed run

**File:** `devscene-flow-host/src/devscene_flow_host/host/terminal_loop.py` (`GuardedLoopFunctions._before_pick`) — "undo = files.to_undo()"
**Class:** Wrong behaviour
**Failure:** If an implementer in a typed run changes only its per-task file and returns `implemented`, then the redo's `pick_entry` puts that file back to `HEAD`, and the task's commit lacks the change that the headless run's commit holds for the same answers.

When `commit_entry` answers `no_work` (the wrapper's exit 5), the graph goes from `commit` back to `pick` in the same call. `TaskFiles` still has the task open there, so `_before_pick` treats it as an interrupted task: it sets the task's files aside and puts them back. A headless drive restores nothing between `no_work` and `pick`, so the change stays and lands with the redone task.

This is reachable in normal use. A file in the per-task folder is not a work file, and `plugin/agents/layer-implementer.md` → **Ask or assume.** has the implementer write its `**Assumption:** ` lines there. The branch reviewers read those lines from the committed file. The task prompt requires that, for the same plan and the same agent answers, both routes leave the same files and commits.

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py` drove `_Case` of `tests/test_terminal_implementation_agreement.py` both ways with two answers: `implements({TASK: <the task file with an **Assumption:** line>})`, then `implements({"one.txt": "one\n"})`. The headless commit of Task 1 held `one.txt`, the story index and `task_1_plan.md`. The terminal's held only `one.txt` and the story index, and the assumption was gone from the tree. With the fix below patched in, the two outcomes compared equal.

**Fix:** skip the undo when `pick_entry` follows a `no_work` answer in the same call. Keep the task open, so that its files stay the task's and the next hand-out keeps the first hand-out's `users`.

1. In `terminal_loop.py`, import `NO_WORK_OUTCOME` from `devscene_flow_host.host.entry_loop`, and add this to the end of `GuardedLoopFunctions.__init__`:

   ```python
   self._redoes = False
   ```

2. In `GuardedLoopFunctions.run`, replace the block after `result = await self._inner.run(call)` with:

   ```python
   if call.function == COMMIT_ENTRY and isinstance(result, Completed):
       self._redoes = result.outcome == NO_WORK_OUTCOME
       if result.outcome in (COMMITTED_OUTCOME, LANDED_WRONG_OUTCOME):
           self._files.closed()
   return result
   ```

3. In `_before_pick`, read and clear the flag first, and keep the story index checks as they are:

   ```python
   root, files = self._repo_root, self._files
   redoes, self._redoes = self._redoes, False
   ```

   Then replace `if unit is None:` with `if unit is None or redoes:`.

4. In the module docstring, extend the `At pick_entry` item: after "With a task open, what it left is put back and copied aside, and it is closed." add "Where the pick follows a commit of this call that found no work, nothing is put back and the task stays open, as in a headless drive."

5. In `devscene-flow-host/README.md`, in the bullet **What follows at `pick`.** under **The user's changes and the files of a task.**, add: "A task that is redone in the same call because its commit found no work keeps its files."

6. In `devscene-flow-host/tests/test_terminal_implementation_agreement.py`, add this case after `test_a_task_with_no_work_is_done_again`:

   ```python
   def test_a_task_with_no_work_keeps_what_it_recorded(
       tmp_path: Path, monkeypatch: pytest.MonkeyPatch
   ) -> None:
       record = "### Task 1 — one\n\nDraft 0.\n\n**Assumption:** the cache is shared\n"
       agreed = _implemented(
           tmp_path,
           monkeypatch,
           [_ONE],
           [implements({TASK: record}), implements({"one.txt": "one\n"})],
           prompts=[_prompt(1, "one"), _prompt(1, "one")],
           commits=[_task(1, "one", "one.txt")[:2] + (("one.txt", STORY, TASK),)],
           story=_ONE_CLOSED,
       )
       assert agreed.outcome.files[TASK] == record
   ```

A blocker, a stop or a cut session still undoes the task. The next call starts with a new `GuardedLoopFunctions`, whose flag is unset, and `docs/cli.md` describes that undo.

Run the one test file this fix edits: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_terminal_implementation_agreement.py`.
