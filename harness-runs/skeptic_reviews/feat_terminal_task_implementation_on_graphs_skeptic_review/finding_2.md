### 2. A nested repository or a moved submodule in the user's checkout counts as a task's work, so a task that changed nothing is ticked

**File:** `devscene-flow-host/src/devscene_flow_host/host/task_files.py` (`TaskFiles.for_commit`) — "self._left_out = _owned(owners, "user")"
**Class:** Wrong behaviour
**Failure:** If an implementer returns `implemented` with no work file changed while the user's checkout holds an untracked nested repository or a submodule at another commit, then the typed run commits and ticks the task, where the same answer in a clean checkout has the task done again.

The commit wrapper counts every listed change as work unless the leave-out list names it (`cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_stage_set`). Its listing holds an untracked nested repository as `<path>/`, and a submodule whose checked-out commit moved as `<path>`. It then stages neither, by its own staging rule. The flow host never names them, because `uncommitted_changes` leaves both out by design. So `--require-work` is satisfied by a path that is never committed, exit 5 does not come, and the entry is ticked over an index-only commit.

A headless run restores its run copy at the start. A typed run works in the user's checkout and must live with what is there: a linked worktree or a clone kept inside the repository is enough. `harness-runs/lessons.md` states the rule this breaks: "A unit's tick never lands without its work".

**Confirmed by a probe.** `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<probe>.py` drove `_Run` of `tests/test_terminal_loop.py`, whose wrapper is the real one. The implementer returned `implemented` and changed nothing:

| The user's checkout | What followed |
|---|---|
| clean | "Task 1 not committed: no work file in the tree — redoing the unit from pick" |
| an untracked nested repository | `feat: Task 1 — one` committed, Task 2 handed out |
| a submodule moved to a new commit | `feat: Task 1 — one` committed, Task 2 handed out |

With the fix below patched in, all three had Task 1 done again, and a second return that did change `a.txt` was committed with `a.txt` and the story index alone.

**Fix:** name those paths in the leave-out list. That changes a typed run alone; the wrapper and every headless run stay as they are.

1. In `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, add after `uncommitted_changes`:

   ```python
   def uncommittable_paths(repo_root: Path) -> tuple[str, ...]:
       staged = _inert_git(repo_root, "ls-files", "-z", "--stage").split(b"\0")
       links = {
           os.fsdecode(entry.partition(b"\t")[2]) for entry in staged if entry.startswith(b"160000 ")
       }
       links |= {rel for rel, (_, kind, _) in _head_entries(repo_root).items() if kind == "commit"}
       others = _inert_git(repo_root, "ls-files", "-z", "--others", "--exclude-standard").split(b"\0")
       embedded = {os.fsdecode(name) for name in others if name.endswith(b"/")}
       return tuple(sorted({rel for rel in links if _disk_mode(repo_root / rel) is None} | embedded))
   ```

   In the module docstring, say after the `uncommitted_changes` paragraph: "`uncommittable_paths` is what that mapping leaves out, sorted and spelled as git lists it: each submodule of `HEAD` or the index, changed or not, unless a file or a link stands there now, and each untracked embedded repository with its final `/`." Add `uncommittable_paths` to the bold list of readers that must run nothing the configuration names.

2. In `task_files.py`, import it, and in `for_commit` replace the assignment with:

   ```python
   # The commit wrapper stages none of these and would count each as the task's work.
   self._left_out = _owned(owners, "user") + uncommittable_paths(self._repo_root)
   ```

   In `leave_out_file`'s docstring, replace "The repo-relative list of the user's paths of the last `for_commit`" with "The repo-relative list of the user's paths of the last `for_commit`, and of the submodules and embedded repositories, which no commit takes".

3. In `devscene-flow-host/README.md`, in the bullet **What follows at `commit`.** that opens "The user's files are left out: `leave_out_file` lists them beside the record", add at its end: "The list also names every submodule and untracked embedded repository, which the wrapper commits none of and would count as the task's work."

4. In `devscene-flow-host/tests/test_git_tracked.py`, extend `test_a_submodule_and_an_embedded_repository_are_left_out`: at its end, `uncommittable_paths(root)` is `("embedded/", "module")`.

5. In `devscene-flow-host/tests/test_terminal_loop.py`, add this case after `test_an_answer_about_a_task_with_no_work_reaches_that_task`:

   ```python
   @pytest.mark.parametrize("submodule", [False, True], ids=["embedded", "submodule"])
   def test_a_repository_inside_the_checkout_is_no_work_of_a_task(run: _Run, submodule: bool) -> None:
       inner = run.root / "vendor"
       inner.mkdir()
       git(inner, "init", "-q")
       git(inner, "config", "user.name", "r")
       git(inner, "config", "user.email", "r@r")
       run.write("vendor/f", "f\n")
       commit(inner, [inner / "f"], "one")
       if submodule:
           run.commit("vendor")
           run.write("vendor/f", "g\n")
           commit(inner, [inner / "f"], "two")
       before = run.status()
       run.hands_out()
       run.outcome("implemented")
       assert run.hands_out() == _PROMPT_1
       assert _TASK_1 not in run.subjects()
       run.implements(a="agent 1\n")
       assert run.hands_out() == _PROMPT_2
       assert run.committed(_TASK_1) == ["a.txt", _INDEX]
       assert run.status() == before
   ```

Run the two test files this fix edits, one command each: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_git_tracked.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_terminal_loop.py`.
