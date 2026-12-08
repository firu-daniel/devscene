### 1. A skeptic `PASS` at `generate` over the committed index escalates, though the same `PASS` at `answer` goes on to the meta-review

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` (`EntryLoopExecutor._verdict`), "if dispatch.node == ANSWER_NODE:"

**Problem.** On the clean-pass variant, `_verdict` checks whether git tracks the index only when the `PASS` comes from `ANSWER_NODE`. A `PASS` from `GENERATE_NODE` goes straight to `if written: return Failed("agent", f"{agent} {PASS_OUTCOME} left {index} on disk")`.

The `task_skeptic_review` row can still reach `generate` with the index tracked. `host/loop_entry.py` → `decide_loop_entry` says that when a park at `commit_questions` or `questions_push` is answered, the drive *"reads on to the `generator` branch below"*. With `C2g` open and no review-park pair pending, that branch is `StartLoop(GENERATE_NODE)`. The story's **Decided** list names this route too: *"A question park reached with no captured questions re-enters at `generate` … over the tracked index"*. Here is the sequence:

1. `skeptic-reviewer` returns `FAIL` with questions.
2. `commit_questions` commits the index, so git now tracks it.
3. `questions_push` fails and parks at itself.
4. The operator answers the park. The next drive enters at `generate`. `clear_stale_review` keeps the index because it is tracked.
5. `skeptic-reviewer` runs again and returns `PASS`, meaning "no net-new finding".
6. `_verdict` returns `Failed("agent", "skeptic-reviewer PASS left <state_dir>/skeptic_reviews/<branch>_skeptic_review.md on disk")`. `generate` routes `error` to `<escalate>`.

The answer to that escalation comes back as a `context_notes:` line on the next `generate`. That `generate` runs over the same tracked index, so another `PASS` escalates again. This is the loop this branch fixed for `answer`. `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row` → **An answer's `PASS` over the committed index goes on to the meta-review.** gives the reason: *"the committed findings still need C2.2 to C2.4. Escalating instead would park on a pair the next drive re-dispatches, so the run would escalate again and never leave Phase C2"*. The same reason applies to `generate`.

How this was established: by reading only. Nothing was run. I read `_verdict`, the module docstring of `host/loop_prompts.py`, `host/loop_entry.py` → `decide_loop_entry` (the `COMMIT_QUESTIONS` / `QUESTIONS_PUSH_NODE` branch, then `StartLoop(GENERATE_NODE)`), and the shipped graph's `generate` → `error` → `<escalate>` route as `devscene-flow-host/README.md` → **The meta-reviewed variant.** states it. No probe drove a failed push. Whether `skeptic-reviewer`'s second run actually returns `PASS` was not observed. That is why this is a Should Fix and not a Must Fix.

**Fix.** Read a `PASS` over a git-tracked index the same way at `generate` and at `answer`.

1. In `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py` → `EntryLoopExecutor._verdict`, widen the tracked check. `GENERATE_NODE` is already imported.

   ```python
   if dispatch.node in (GENERATE_NODE, ANSWER_NODE):
       try:
           tracked = await asyncio.to_thread(is_tracked, self._repo_root, index)
       except RecordError as error:
           return Failed("agent", str(error))
       if tracked:
           outcome = QUESTIONS_OUTCOME if questions else FAIL_OUTCOME
           return Completed(outcome, result.detail)
   ```

   In the same file's module docstring, change the two `PASS` bullets under *"With `generator.verdicts`"* to read:
   - `` `PASS` at `generate` or `answer` with `<index>` not tracked by git (`records/git_tracked.py` → `is_tracked`; its `RecordError` is `Failed("agent", <message>)`): `<index>` a file is `Failed("agent", "<agent> PASS left <index> on disk")`; questions make it `Completed("pass_questions", <detail>)`. ``
   - `` `PASS` at `generate` or `answer` with `<index>` tracked — the committed findings of a `FAIL` with questions, still owed their meta-review, met at `answer` once its park is answered and at `generate` once an answered `commit_questions` or `questions_push` park re-enters there — is `Completed("questions", <detail>)` with questions, else `Completed("FAIL", <detail>)`. ``

2. In `devscene-flow-host/tests/test_loop_prompts.py`, add `test_a_verdicts_pass_at_generate_over_a_committed_index_reads_as_fail`. Model it on `test_a_verdicts_pass_at_answer_over_a_committed_index_reads_as_fail`: the same planted, committed index and the same question-free `PASS` return, with the dispatch's node set to `GENERATE_NODE`. Assert `Completed("FAIL", …)`. Also add `test_a_verdicts_pass_at_generate_over_a_committed_index_with_questions_is_questions`, modelled on `test_a_verdicts_pass_at_answer_over_a_committed_index_with_questions_is_questions`. Assert `Completed("questions", …)` and that the questions are recorded. Leave `test_a_verdicts_pass_at_generate_leaving_the_index_on_disk_fails_the_dispatch` unchanged: its index is untracked, so it still fails.

3. In `devscene-flow-host/README.md` → **The clean-pass variant.**, change *"a `PASS` at `generate`, or at `answer` over an index git does not track, is `Failed(…)`"* to *"a `PASS` at `generate` or `answer` over an index git does not track is `Failed(…)`"*. Change *"a `PASS` at `answer` over a git-tracked index is read as `FAIL`"* to *"a `PASS` at `generate` or `answer` over a git-tracked index is read as `FAIL`"*. Keep each sentence's remaining wording.

4. In `plugin/instructions/plan_orchestration_instructions_core.md` → `### C2.4 Fix loop`, in the script-driven paragraph, replace *"Its return is read as C2.1's, with one exception: a `PASS` from it while git tracks `<skeptic_review_path>`"* with *"Its return is read as C2.1's, with one exception, which also holds for the generating dispatch: a `PASS` while git tracks `<skeptic_review_path>`"*. Leave the rest of that sentence unchanged.

5. In `docs/flow-graph-walker.md` → `### Phase C2 — the skeptic review row`, append one sentence to the bullet **An answer's `PASS` over the committed index goes on to the meta-review.**, before its **Reason:**: *"A `PASS` at `generate` over that index — met when an answered `commit_questions` or `questions_push` park re-enters there — is read the same way."*

Verify with the one test file this fix edits, run from the repository root:

```
bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py
```

The full suite runs later, in the Run gates phase.

- **Deviations from plan:** (devscene-flow-host layer) The widened tracked check runs `git ls-files` at `generate` too, so the three existing `generate` `PASS` tests whose planted root was no git repository — `test_a_verdicts_pass_with_no_index_passes_through_and_clears_the_questions`, `test_a_verdicts_pass_with_questions_becomes_pass_questions_and_is_recorded` and `test_a_verdicts_pass_at_generate_leaving_the_index_on_disk_fails_the_dispatch` — failed with `RecordError` (`git ls-files … exited 128 (fatal: not a git repository …)`). Each now runs `_git(root, "init", "-q")` before planting, as the `answer` untracked-index test already does; their assertions are unchanged, so the third still asserts the untracked index fails the dispatch.
- **Deviations from plan:** (general layer) This layer did only fix step 5, the `docs/flow-graph-walker.md` sentence. The verify line's `tests/test_loop_prompts.py` run was not carried out here: this layer neither created nor edited that file, so the run is deferred to the Run gates phase, whose suite runs it. The whole-tree `bash scripts/typecheck.sh` passed, and so did the tree guards selected by the changed-path set.
