### 1. A user's git-ignored file is committed and pushed, or removed, when a task changes an ignore rule

**File:** `devscene-flow-host/src/devscene_flow_host/host/task_files.py` (`TaskFiles.hand_out`) — "self._users = self._changes()"
**Class:** Wrong behaviour
**Failure:** If a task's implementer removes the ignore rule that covered a file the user already had, such as `.env`, then the next `returned` call commits that file with the task and pushes it, with no question asked.

`hand_out` records as the user's only the paths `uncommitted_changes` lists, and that listing leaves out ignored files (`--exclude-standard`). When the implementer edits `.gitignore`, the user's file becomes a change that the record does not know, so `returned` puts it into `runs`:

- at `commit_entry` it is in no `--leave-out` list, so the task's commit takes it, and the graph's `push` node sends it;
- after a cut session or a blocker, `to_undo` names it, so `set_aside` removes it from its place and keeps only a copy.

A typed run works in the user's own checkout, where such files are common. The task prompt says that a change the run did not make is neither discarded nor committed "in any file of the repository", and that the documentation names every other case in which the run cannot tell the two apart. No document names this one, and the run can tell: the file was there at the hand-out.

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py` drove `_Run` of `tests/test_terminal_loop.py` with a committed `.gitignore` that covers `.env`, and an `.env` on disk. `git status` was empty before the hand-out. The implementer dropped the rule:

- after its return, `feat: Task 1 — one` held `.env`, `.gitignore`, `a.txt` and the story index, and nothing was asked;
- after a cut session, `.env` was gone from the checkout and lay under `state/scratch/set-aside-feat_x/`.

With the fix below patched in, both cases ended in one question that names `.env`, and the file stayed in place. That a real push then sends the file was read from the graph, not run.

**Fix:** record the files git ignores at the hand-out as the user's, with a fingerprint no change can have. `_owner` then finds such a file `shared` as soon as it becomes a change, and the run asks about it once, as for every other shared file.

1. In `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, add after `uncommitted_changes`:

   ```python
   def ignored_files(repo_root: Path) -> tuple[str, ...]:
       listed = _inert_git(
           repo_root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard"
       ).split(b"\0")
       return tuple(os.fsdecode(name) for name in listed if name and not name.endswith(b"/"))
   ```

   In the module docstring, say after the `uncommitted_changes` paragraph: "`ignored_files` is every untracked file git ignores, each by its own path and never as a folder." Add `ignored_files` to the bold list of readers that must run nothing the configuration names.

2. In `task_files.py`, import `ignored_files`, and add the constant and the method:

   ```python
   # The fingerprint of a file git ignored when the user's files were recorded. No change has it.
   IGNORED: Final = "ignored"
   ```

   ```python
   def _users_now(self) -> dict[str, str]:
       own = f"{self._state_dir}/"
       ignored = (rel for rel in ignored_files(self._repo_root) if not rel.startswith(own))
       return {**dict.fromkeys(ignored, IGNORED), **self._changes()}
   ```

   Use `self._users_now()` in place of `self._changes()` in the two assignments to `self._users`, in `hand_out` and in `save`.

3. In the docstring of `task_files.py`:
   - after "a path of `users` with another fingerprint is shared;" add "so is a file git ignored at the hand-out, which `users` holds as `IGNORED`, once it is a change;"
   - in "Deliberately not covered", replace "A file git ignores, which no commit takes." with "A file git ignores under the state directory, which is the run's own."

   In `TaskFilesRecord`'s docstring, add after the sentence on `users`: "A file git ignored then is in it too, as `IGNORED`."

4. In `devscene-flow-host/README.md`, in the bullet **How they are told apart.** that opens "With no task open, every file is the user's.", add after "One uncommitted at the hand-out and changed since is shared.": "So is a file git ignored at the hand-out, outside the state directory, once a changed ignore rule makes it a change."

5. In `docs/cli.md`, add this item directly after the one that opens "*A file you and the implementer both changed.*":

   ```markdown
     - *A file git ignored.* When a task changes an ignore rule and a file of yours is no longer ignored, the run asks about that file in the same way. To keep it out of the commit, put the rule back or move the file away before you answer.
   ```

6. In `devscene-flow-host/tests/test_git_tracked.py`, add a case for `ignored_files`: with `*.log` and `out/` ignored, `a.log` and `out/x` on disk and an untracked `b.txt`, the answer is `("a.log", "out/x")`.

7. In `devscene-flow-host/tests/test_terminal_loop.py`:
   - its checkout ignores `bin/`, so in `test_a_failed_attempt_goes_out_again_and_keeps_the_first_users` compare `{rel: state for rel, state in record.users.items() if state != IGNORED}` in place of `record.users`;
   - add these two cases after `test_a_file_both_changed_is_asked_about_once_then_committed_whole`:

   ```python
   def _with_an_ignored_file(run: _Run) -> None:
       """The user's `.env` is ignored, and the implementer that is out drops the rule."""
       run.write(".gitignore", _IGNORED + ".env\n")
       run.commit(".gitignore")
       run.write(".env", "mine\n")
       run.hands_out()
       run.write(".gitignore", _IGNORED)


   def test_an_ignored_file_a_task_uncovers_is_asked_about_before_the_commit(run: _Run) -> None:
       _with_an_ignored_file(run)
       run.implements(a="agent 1\n")
       assert ".env" in run.asks_at("commit")
       assert _TASK_1 not in run.subjects()
       run.write(".gitignore", _IGNORED + ".env\n")
       run.answers()
       assert run.hands_out() == _PROMPT_2
       assert run.committed(_TASK_1) == ["a.txt", _INDEX]
       assert run.read(".env") == "mine\n"


   def test_an_ignored_file_an_interrupted_task_uncovered_is_not_put_back(run: _Run) -> None:
       _with_an_ignored_file(run)
       run.forget()
       assert ".env" in run.asks_at("pick")
       run.answers()
       assert run.hands_out() == _PROMPT_1
       assert run.read(".env") == "mine\n"
       assert run.copies() == {".gitignore": _IGNORED}
   ```

Run the two test files this fix edits, one command each: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_git_tracked.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_terminal_loop.py`.
