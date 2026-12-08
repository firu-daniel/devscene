### 2. `ReviewAnswers.kept()` has no production caller: `_held` reads the pending pairs from disk instead

**Site:** `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` → `class ReviewAnswers` → `def kept(self)` (`return tuple(sorted(pair.index for pair in self._pairs))`). Its docstring clause is in the module docstring's `ReviewAnswers` bullet: "`kept()` is every pair's index, ascending."

**Grade.** Should Fix (check 1: dead code). The behaviour is delivered: `_held` builds the review pairs' indices from `records/review_park.py` → `pending_review_answers`, so the park's `held:` list is correct and no wrong result is observable. What is wrong is a public method, stated in the module docstring as part of the class's contract, that nothing in production calls.

**Problem.** `UnitAnswers.kept()` has a caller: `host/engine_run.py` → `_held` reads it on a park to name the escalations the drive still holds. The `UnitAnswers` docstring bullet says so. `ReviewAnswers.kept()` was added to mirror it but was never wired. For the review pairs, `_held` calls `records/review_park.py` → `pending_review_answers(worktree, state_dir, branch, index)` directly (`kept.extend(pair.index for pair in pending)`). No `ReviewAnswers` instance reaches `_held` at all, since `run_entry_loop` builds the only one and drops it after the drive.

The proof: `grep -rn "\.kept()" devscene-flow-host/src` returns one call, `engine_run.py`'s `UnitAnswers(...).kept()`. The only call of `ReviewAnswers.kept` is `devscene-flow-host/tests/test_loop_answers.py` → `test_kept_is_ascending_whatever_the_input_order`, which tests the dead method itself.

**Fix.**
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`, delete the method `def kept(self) -> tuple[int, ...]:` and its body from `class ReviewAnswers`. Leave `UnitAnswers.kept` alone.
- [ ] In the same file's module docstring, in the `ReviewAnswers` bullet, change "`consumed()` is those indices in the order marked; `kept()` is every pair's index, ascending." to "`consumed()` is those indices in the order marked."
- [ ] In `devscene-flow-host/tests/test_loop_answers.py`, delete the test `test_kept_is_ascending_whatever_the_input_order`. In that file's module docstring, change "`deliver` returns the same tuple on every call, and `kept` is every pair's index, ascending, whatever the input order." to "`deliver` returns the same tuple on every call."
