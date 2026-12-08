### Task 13 — Wire the meta-reviewed row into one loop drive

**Goal:** `host/loop_run.py` → `run_entry_loop` composes the pieces Tasks 7–12 built into one drive of a generator row:
- the stale-index removal before a generating dispatch;
- one `ReviewMemory` shared by the prompt builder and the executor;
- the pending review answers, delivered to the `answer` dispatch and consumed once a review commit lands;
- the recorded questions on the drive's outcome for the park.

**Depends on:**
- Task 8: `host/stale_review.py` → `clear_stale_review(row, *, repo_root, state_dir, branch, narrate) -> tuple[str, ...]`, removing the rendered index and its findings folder only when git tracks neither.
- Task 10: `host/loop_prompts.py` → `ReviewMemory` (`questions() -> tuple[str, ...]`); `LoopPromptBuilder(…, review=, answer_pairs=)`; `EntryLoopExecutor(…, review=)`.
- Task 11: `decide_loop_entry`, which can now answer `StartLoop("answer")` and `StartLoop("meta_flip")`.
- Task 12: `host/loop_answers.py` → `ReviewAnswers(pairs, label)` with `deliver()`, `review_committed(label)` and `consumed()`.
- Task 6: `records/review_park.py` → `pending_review_answers(repo_root, state_dir, branch, index_path)`.

**The rules this wiring keeps.**
- The removal runs only for a drive entering at `generate`. It must never run before an `answer` entry: a committed index pending an answer is tracked anyway, but the pending answer is the only copy of the user's ruling.
- Every row with a generator gets the removal — the parity and architecture rows too — because they share the generating path. The *"PASS left <index> on disk"* failure is what a surviving untracked index causes there.
- A drive whose entry is not `StartLoop` builds no `ReviewAnswers` and removes nothing.

**Where this task stops.** It changes the drive's composition only. Writing the review-question park from `LoopOutcome.review_questions` is Task 14's (`host/loop_exits.py`). Holding unlanded review pairs on a park is Task 18's (`host/engine_run.py` → `_held`). Rows with no `meta` and no `questions_origin` run exactly as today, apart from the removal before `generate`, which changes nothing when no untracked index exists.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_run.py`
- `devscene-flow-host/tests/test_loop_run.py`

**Work:**

- [ ] `LoopOutcome` gains `review_questions: tuple[str, ...] = ()`, set on every exit from the drive's `ReviewMemory.questions()`, so the exit handler can write the park after the drive has returned.
- [ ] After `decide_loop_entry` answers `StartLoop(GENERATE_NODE)` for a row with a `generator`, call `clear_stale_review` with the drive's narrator before `start_run`. Build one `ReviewMemory` for every generator row and hand it to both `LoopPromptBuilder` and `EntryLoopExecutor`.
- [ ] For a generator with `questions_origin`, build `ReviewAnswers(pending_review_answers(worktree, state_dir, branch, <rendered index>), generator.label)` once, after `decide_loop_entry` answers `StartLoop` or `ContinueLoop`. Pass its `deliver` as the builder's `answer_pairs`. Chain `on_committed` so both `UnitAnswers.unit_committed` and `ReviewAnswers.review_committed` run. The outcome's `consumed` is the `UnitAnswers` indices then the `ReviewAnswers` ones, without duplicates.
- [ ] Restate the module docstring's rule for all four additions, in its numbered voice.
- [ ] `tests/test_loop_run.py`, driving a meta row planted in the test over `tests/entry_loop_graph.py` → `entry_loop_graph(…, meta_review=…)`, with the suite's fake `claude` and fake wrapper. Cases:
  - an untracked index left on disk is removed and narrated before `generate` runs;
  - a committed index with a pending answered pair enters at `answer`, and that dispatch's prompt ends with ` Park answer: <q> + <a>.`;
  - after the drive's `commit_review` lands, the pair's index is in `consumed`;
  - a `branch-reviewer` return carrying questions ends at the `<review_ask>` interrupt, with `review_questions` holding them verbatim;
  - an `ARCHITECTURE_ROW` drive with an untracked index removes it before `generate`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes, the existing cases unchanged.
- A drive entering at `answer` narrates no removal line.

**Deviations from plan:**
- **Assumption:** the rules say "a drive whose entry is not `StartLoop` builds no `ReviewAnswers`", but the Work bullet says to build it "after `decide_loop_entry` answers `StartLoop` or `ContinueLoop`". I followed the Work bullet, which is more specific and puts `ReviewAnswers` where `UnitAnswers` is already built. I read the rule as covering `LoopDone` / `LoopStillParked`, which return before anything is built. A `ContinueLoop` resumes at a function node and never dispatches `answer`, so its `ReviewAnswers` is never delivered and consumes nothing. Either reading gives the same `consumed`, and the change is a one-condition edit in `run_entry_loop` if a reviewer wants the narrower one.
