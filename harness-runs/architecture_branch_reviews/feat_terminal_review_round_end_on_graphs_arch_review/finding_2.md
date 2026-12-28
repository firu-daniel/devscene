### 2. Give the "file is as `HEAD` has it" test one owner in `records/git_tracked.py`

**Sites:**

- `devscene-flow-host/src/devscene_flow_host/host/review_complete_run.py` → `_summary_as_in_head`
- `devscene-flow-host/src/devscene_flow_host/host/review_digest_run.py` → `_digest_as_in_head`

**Grade:** Should Fix.

**Problem.** This branch adds the same test to two sibling modules. Only the way each finds its path differs. The rest is identical:

```python
return rel not in uncommitted_changes(request.worktree) or bool(
    stored_as_committed(request.worktree, [rel])
)
```

The negated form was already inline in `host/terminal_closing.py` → `GuardedClosingFunctions._note` and in `host/terminal_loop.py` → `_before_pick`, so the branch brings the copies to four.

`.claude/context/conventions.md` → `### Where a new responsibility goes` says *"A responsibility that already has a home does not get a second one"* and *"Before adding a copy of anything, grep for it, and import the owner instead"*. Whether one path differs from `HEAD` is a fact read from git, so by `.claude/context/devscene-flow-host.md` → `## The internal layers` its home is `records`, beside the two readers it combines.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py`, add a public function after `uncommitted_changes`:

   ```python
   def is_as_committed(repo_root: Path, rel: str) -> bool:
       return rel not in uncommitted_changes(repo_root) or bool(stored_as_committed(repo_root, [rel]))
   ```

   State it in the module docstring's rule: whether `rel` is not in `uncommitted_changes`, or `stored_as_committed` names it; a path absent both on disk and in `HEAD` is. Add its name to the docstring's list of functions that run outside the sandbox.
2. In `review_complete_run.py` and `review_digest_run.py`, have the two helpers find `rel` as they do now and return `is_as_committed(request.worktree, rel)`. Drop the imports of `stored_as_committed` and `uncommitted_changes` there.
3. In `terminal_closing.py` → `_note` and `terminal_loop.py` → `_before_pick`, replace the inline test with `not is_as_committed(…)`. Drop an import only where nothing else in the module uses it.
4. Add the name to the `records` row of `devscene-flow-host/README.md` → `## The layers`, in the `records/git_tracked.py` list.
5. Add cases to `devscene-flow-host/tests/test_git_tracked.py`: unchanged; changed; absent on both sides; new and untracked; and a file that differs from `HEAD` only by a line-ending conversion.

Behaviour does not change at any of the four sites.

**Verification:** the new cases of `tests/test_git_tracked.py` pass, and the type check passes.
