### 3. `put_back.py` copies the failed-git-call error that `read_delivery` already builds

**File:** `devscene-run-report/src/devscene_run_report/render/put_back.py` (`_git`) — "exited {result.returncode} ({first})"

`_git` runs `run_git` and turns a non-zero exit into a `RecordError` naming the command and git's first stderr line. In the same package, `devscene-run-report/src/devscene_run_report/records/task_run_review.py` (`read_delivery`) — "exited {result.returncode} ({first})" — already holds the same lines. `.claude/context/conventions.md` → **Before adding a copy of anything, grep for it** asks for one owner, and `.claude/context/devscene-run-report.md` → `## Records, and how one is read` states this error form as one rule. Two copies let the message drift. No behaviour is wrong today, so this is not a Must Fix.

**Fix:** give the checked call one owner beside `run_git`, which both sites already import.

1. In `devscene-flow-host/src/devscene_flow_host/records/unit_commits.py`, add directly after `run_git`:

   ```python
   def checked_git(repo_root: Path, *args: str) -> bytes:
       """`run_git`'s stdout; a non-zero exit is a `RecordError` with git's first stderr line."""
       result = run_git(repo_root, *args)
       if result.returncode != 0:
           lines = result.stderr.decode("utf-8", errors="replace").splitlines()
           first = lines[0] if lines else "no message"
           raise RecordError(
               f"git {' '.join(args)} in {repo_root} exited {result.returncode} ({first})"
           )
       return result.stdout
   ```

2. In `put_back.py`, delete `_git` and call `checked_git` with the same arguments in the two places `put_back_summary` calls it, for `status` and for `reset`. Import `checked_git` instead of `run_git`, and remove the `RecordError` import, which no other code in the module uses.

3. In `task_run_review.py` → `read_delivery`, replace the body of the `else` branch with:

   ```python
   counted = checked_git(repo_root, "rev-list", "--count", f"{REMOTE}/{branch}..HEAD", "--")
   unpushed = int(counted.decode("ascii").strip())
   ```

   Import `checked_git` beside `run_git`, which the `rev-parse` call above still uses. Keep the `RecordError` import, which `_text` uses.

4. In `devscene-flow-host/tests/test_unit_commits.py`, add one case that calls `checked_git(tmp_path, "status", "--porcelain")` where `tmp_path` is not a repository: it raises a one-line `RecordError` starting `git status --porcelain in <tmp_path> exited 128 (fatal: `.

The messages do not change, so the existing cases in `devscene-run-report/tests/test_put_back.py` and `test_review_round_review.py` stay as they are.
