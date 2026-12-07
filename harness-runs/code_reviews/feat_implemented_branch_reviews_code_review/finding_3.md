### 3. A reviewer `PASS` that leaves the index on disk parks at `pass_flip`, and the answer re-runs a flip that refuses again instead of re-dispatching the reviewer

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._generate`) — "result.outcome != FAIL_OUTCOME:"
**Class:** Broken contract
**Failure:** If the reviewer returns `PASS` and leaves its index on disk, then the run driver resumes after the answered `pass_flip` park, and `pass_flip` refuses with the same text and parks again.

The review row checks the reviewer's two contract breaches in different places, and the two recover differently:

- **`FAIL` with no index.** `EntryLoopExecutor._generate` turns this into `Failed("agent", "<agent> FAIL named <index> but wrote no file")`. That is the `generate` dispatch's own failure, so it routes to `<escalate>`. On the next drive the escalation park is not a function-node park. `prepare_drive` therefore runs the restore, and `decide_loop_entry` sees `*g` still open and re-dispatches the reviewer, with the answer delivered as `context_notes:`. The reviewer is asked again.
- **`PASS` with an index left on disk.** `_generate` returns every non-`FAIL` result untouched. The graph routes the `PASS` to `pass_flip`, where `EntryLoopFunctions._review` returns `Failed("agent", "flip_review_entry at 'pass_flip': the reviewer passed yet left <index> on disk")`. That routes to `<ask>` resuming at `pass_flip`, a function-node park whose question is "Re-run `pass_flip`?".
  - Once that park is answered, `host/loop_run.py` passes `keep_walk=answered_function_park(...)`, which is true. So `host/drive_start.py` → `prepare_drive` skips the restore that would have removed the untracked index, and `decide_loop_entry` answers `ContinueLoop` at `pass_flip`.
  - Unless a person has deleted the file in the run copy by hand, `pass_flip` refuses with the same text and parks again.
  - Even when a person does delete it, the run then ticks `*g` on a `PASS` that came with a findings index, and that index is never reviewed. The reviewer is never asked again on this route.

So the one recovery that matches the `FAIL` case, re-dispatching the reviewer, is unreachable here. The answer the park asks for does not move the run until someone edits the run copy by hand. `test_flip_review_entry_fails_when_the_pass_left_an_index` (`devscene-flow-host/tests/test_entry_loop.py`) shows the authors treat this shape as reachable.

This breaks the lessons ledger entry `harness-runs/lessons.md` → `## Unattended control loops`: "A park the run cannot honour on resume is not a park: an outcome the next drive would refuse again fails the run instead of offering a re-run." The `pass_flip` park offers exactly such a re-run: the next drive refuses it again with the same text. The park body's "Answering re-runs `pass_flip` once its cause is fixed" does not lift the grade, because the cause can only be fixed by a hand edit outside the run, and even then the written index is dropped unreviewed. A ledger entry is a Must Fix trigger of this reviewer's checklist, and the failure sentence above completes, so the grade is Must Fix.

Confirmed by reading `host/loop_prompts.py`, `host/entry_loop.py`, `host/loop_run.py`, `host/drive_start.py` and `host/loop_entry.py`. No probe was run.

**Fix:** catch the breach at `generate`, as the `FAIL` breach is caught.

1. In `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` → `EntryLoopExecutor._generate`, replace the early return

   ```python
   result = await self._inner.run(dispatch)
   if not isinstance(result, Completed) or result.outcome != FAIL_OUTCOME:
       return result
   ```

   with

   ```python
   result = await self._inner.run(dispatch)
   if not isinstance(result, Completed):
       return result
   index = loop_path(self._row.index, state_dir=self._state_dir, branch=self._branch)
   if result.outcome == PASS_OUTCOME:
       if (self._repo_root / index).is_file():
           return Failed(
               "agent", f"{dispatch.agent} {PASS_OUTCOME} left {index} on disk"
           )
       return result
   if result.outcome != FAIL_OUTCOME:
       return result
   ```

   Then delete the second `index = loop_path(...)` line further down, the one that sits just before `named = self._repo_relative(detail)`, since `index` is now bound above. Add `PASS_OUTCOME: Final = "PASS"` beside `FAIL_OUTCOME` in the same module, because there is no existing constant to import.

2. In the module docstring's `EntryLoopExecutor.run` at `GENERATE_NODE` bullet, add this sentence after the `Completed("FAIL")` clauses: "A `Completed("PASS")` while the rendered `row.index` is a file under `repo_root` is `Failed("agent", "<agent> PASS left <index> on disk")`, the `generate` dispatch's own failure, so `flip_review_entry` never runs over a written index."

3. Keep the check in `host/entry_loop.py` → `EntryLoopFunctions._review` as it is: it is now defensive. Update its docstring sentence to say so, with the same wording the `commit_review` sentence already uses: "— the executor fails the reviewer's dispatch first, so this is defensive —".

4. In `devscene-flow-host/tests/test_loop_prompts.py`, add a case beside `test_a_generate_fail_naming_the_planted_index_passes_through`. It plants the architecture index as that case does, runs `_executor(_Inner(Completed("PASS")), root, row=_ARCH_ROW)` on `_generate()`, and asserts the result equals `Failed("agent", "architecture-reviewer PASS left state/architecture_branch_reviews/feat_x_arch_review.md on disk")`. Add a second case with no index planted asserting `Completed("PASS")` passes through unchanged. Mention both in the file's header rule.

Verify with the one test file this fix edits, from the repository root: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py`.
