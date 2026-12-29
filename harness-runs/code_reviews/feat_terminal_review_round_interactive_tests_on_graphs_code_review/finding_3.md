### 3. Read a round's commits in one place in the new suites

**File:** `devscene-flow-host/tests/test_terminal_round_tests_agreement.py`, `devscene-flow-host/tests/test_terminal_round_tests_interruptions.py` and `devscene-flow-host/tests/test_terminal_round_tests_users_changes.py`, each at `def _commits(run: RoundPlanningRun, before: str)` and `def _head(run: RoundPlanningRun)`; and `devscene-flow-host/tests/test_terminal_round_tests_takeover.py`, at `_Commit: TypeAlias = tuple[str, tuple[str, ...]]`

**Problem.** The first three suites were added together, and each carries the same two helpers with the same bodies: `_head`, the id of `HEAD`, and `_commits`, the subject and files of every commit after a given one. All four suites declare the same `_Commit` alias, the fourth without the helpers. All four already drive the run through one support module, `devscene-flow-host/tests/round_planning_run.py`. `.claude/context/conventions.md` → `## The layers` says: "Before adding a copy of anything, grep for it, and import the owner instead".

It is not a Must Fix: the copies agree today, and no test gives a wrong result.

**Fix.**

1. In `devscene-flow-host/tests/round_planning_run.py`, add beside its other module-level names:

   ```python
   # A commit's subject and files.
   CommitFiles: TypeAlias = tuple[str, tuple[str, ...]]
   ```

   and, in `RoundPlanningRun`, directly after `assert_no_refused_commit`:

   ```python
       def head(self) -> str:
           return git(self.copy, "rev-parse", "HEAD").strip()

       def commits_since(self, before: str) -> list[CommitFiles]:
           """Those after the commit `before`, oldest first."""
           self.assert_no_refused_commit()
           found = []
           for sha in git(self.copy, "rev-list", "--reverse", f"{before}..HEAD").splitlines():
               files = git(self.copy, "show", "--no-renames", "--format=", "--name-only", sha)
               subject = git(self.copy, "show", "--no-patch", "--format=%s", sha).strip()
               found.append((subject, tuple(files.splitlines())))
           return found
   ```

   `TypeAlias` and `git` are imported there already. Add one bullet to the module docstring, after the one on `started`: "`head` is the id of the run copy's `HEAD`, and `commits_since` the subject and files of each commit after a given one. It fails when the run asked for a commit the case had refused."
2. In each of the first three suites, delete `_head`, `_commits` and the `_Commit` alias with its comment. Import `CommitFiles` from `round_planning_run`, use it where `_Commit` stood, and replace `_head(run)` with `run.head()` and `_commits(run, X)` with `run.commits_since(X)`. Drop the import of `TypeAlias` where nothing else in the file uses it.
3. In `devscene-flow-host/tests/test_terminal_round_tests_takeover.py`, delete the `_Commit` alias with its comment, import `CommitFiles` from `round_planning_run`, and use it where `_Commit` stood. Keep `_subjects_and_files`, which reads `LandedCommit` values, and the import of `TypeAlias`, which `_Entry` uses.
4. Change no expected value, and leave the other suites' helpers of the same names alone: they read something else, or predate this branch.

**Verification:**

- `grep -nE "^def (_commits|_head)\(|\b_Commit\b" devscene-flow-host/tests/test_terminal_round_tests_agreement.py devscene-flow-host/tests/test_terminal_round_tests_interruptions.py devscene-flow-host/tests/test_terminal_round_tests_users_changes.py devscene-flow-host/tests/test_terminal_round_tests_takeover.py` finds nothing.
- The four suites this fix edits pass.
