### 3. An answered park at `commit_questions` or `questions_push` continues into a review-question park with no questions in it

**Site:** `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py` → `decide_loop_entry`, at `parked = answered_park(walker, repo_root, state_dir, branch)` / `return ContinueLoop(parked.resume_outcome)`. The question is written at `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` → `_Actor._review_ask`, at `sections = LOOP_REVIEW_QUESTIONS_NOT_CAPTURED.format(agent=generator.agent)`.

**Class:** Wrong behaviour (check 5: a runtime fault)
**Failure:** A Phase B reviewer's questions can be parked without the questions themselves. The user gets a question file that says only "The reviewer `branch-reviewer` returned questions, but they were not captured in this session.", and has nothing to answer. The core requires every item to go through `<ask>` verbatim (`plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **What parks.**).

**Problem.** In `cli/templates/scripts/flows/task_branch_review.graph.json`, a reviewer return with `questions` goes to `commit_questions`, then `questions_push`, then `<review_ask>`. Both function nodes park on `<ask>` and resume at themselves: `commit_questions` on `landed_wrong` and `error`, and `questions_push` on `push_held` and `error`. That `<ask>` park ends the drive.

Once the user answers it, the next drive's `decide_loop_entry` finds `answered_park` holding, because the saved `Interrupt` is at a function node and resumes at itself. It returns `ContinueLoop("answered")`. `run_entry_loop` then builds a fresh `review = ReviewMemory()` and calls `continue_run`. The walk re-runs the function node, reaches `questions_push` → `pushed` → `<review_ask>`, and `act_on_loop_exit` reads `LoopOutcome.review_questions`, which is `review.questions()`. That is empty, because the reviewer that returned the questions ran in the earlier drive. So `_review_ask` writes the `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED` body. `devscene-flow-host/tests/test_loop_exits.py` → `test_a_review_ask_with_no_captured_questions_says_so` pins that body as the intended output.

On a cross-drive continue at these two nodes, the memory is always empty. `ReviewMemory` is filled only by a reviewer dispatch in the same drive, and the `<ask>` park always ends the drive between that dispatch and the continue. So every answered `commit_questions` or `questions_push` park reaches this route.

**The decided fix** (`harness-runs/clarifications/feat_branch_review_driver/answer_3.md`, option (b)):
- When a drive would continue at `commit_questions` or `questions_push` and no questions are captured, enter at `generate` over the tracked index instead. This is what the engine session does after a failed commit: its next session re-enters B.1, and B.1 first applies **A resumed session.** (`## Review questions — every one parks`), then runs the generating dispatch.
- Keep `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED` only as a guard. If a question park is reached with no captured questions anyway, escalate. Do not write a question file the user cannot answer.

The B.1 entry the fix needs already exists. The generator branch of `decide_loop_entry` answers `StartLoop(GENERATE_NODE)` for an open `generator.review_entry`, or `StartLoop(ANSWER_NODE)` when `pending_review_answers` finds an answered review pair still pending, which is B.1's resumed-session rule. `commit_questions` ticks nothing, so `review_entry` is still open. Then `run_entry_loop` runs `clear_stale_review` on `StartLoop(GENERATE_NODE)`, as on any generate entry. That removes an index a failed `commit_questions` left untracked and keeps a committed one.

**Fix.**
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py`, directly after `COMMIT_QUESTIONS: Final = "commit_questions"`, add `QUESTIONS_PUSH_NODE: Final = "questions_push"`.
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/loop_entry.py`, import `COMMIT_QUESTIONS` and `QUESTIONS_PUSH_NODE` from `devscene_flow_host.host.entry_loop`. In `decide_loop_entry`, replace

  ```python
      parked = answered_park(walker, repo_root, state_dir, branch)
      if parked is not None:
          return ContinueLoop(parked.resume_outcome)
  ```

  with

  ```python
      parked = answered_park(walker, repo_root, state_dir, branch)
      if parked is not None and not (
          row.generator is not None and parked.node in (COMMIT_QUESTIONS, QUESTIONS_PUSH_NODE)
      ):
          return ContinueLoop(parked.resume_outcome)
  ```

  so these two parks fall through to the existing `generator` branch below, which needs no change.
- [ ] In the same file's module docstring, in the `planning_entry.answered_park` bullet, after "re-running that node alone.", insert: "On a row with a `generator`, a park at `commit_questions` or `questions_push` is not continued: the reviewer's questions were captured only in the drive that parked, so it reads on to the `generator` branch below, which enters B.1 as the engine session's next session does (`plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.**), and the reviewer re-derives and re-returns its questions."
- [ ] In `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` → `_review_ask`, replace

  ```python
          if not sections:
              sections = LOOP_REVIEW_QUESTIONS_NOT_CAPTURED.format(agent=generator.agent)
  ```

  with

  ```python
          if not sections:
              summary = LOOP_REVIEW_QUESTIONS_NOT_CAPTURED.format(agent=generator.agent).rstrip("\n")
              return await self._escalate(
                  Stop(ESCALATE_BINDING, GENERATE_NODE, generator.agent, FAILURE_OUTCOME, summary, None, (), (), (), ())
              )
  ```

  and add `ESCALATE_BINDING: Final = "<escalate>"` beside `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED`. `Stop`, `FAILURE_OUTCOME` and `GENERATE_NODE` are already imported. The stop is raised at `generate`, which is in `GENERATOR_NODES`, so `_escalate` names the unit `generator.label`. Its park is raised by `task_branch_review generate`, so `decide_loop_entry` holds it as `LoopStillParked("generate")` until it is answered, and then enters at `generate`. `UnitAnswers` keeps that answered pair for the reviewer's next dispatch. Wrap the `Stop(...)` call across lines if the formatter needs it.
- [ ] In the same file's module docstring, in the `REVIEW_ASK_BINDING` bullet, replace "— or `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED` when none was captured." with "When none was captured, which `host/loop_entry.py` → `decide_loop_entry` keeps from happening, it writes no question park and escalates as a `Stop` at `GENERATE_NODE`, reason `error`, its summary `LOOP_REVIEW_QUESTIONS_NOT_CAPTURED`." Keep the rest of the bullet.
- [ ] In `devscene-flow-host/tests/test_loop_exits.py`, rename `test_a_review_ask_with_no_captured_questions_says_so` to `test_a_review_ask_with_no_captured_questions_escalates`. Assert that `run.act(_REVIEW_ASK)` is `"park"`, that `run.question(1)` starts with `"# B loop escalated at generate (error)\n"`, that it contains `"summary: The reviewer `branch-reviewer` returned questions, but they were not captured in this session.\n"`, that it does not contain `"Review park: "`, and that `run.origin(1) == "generate"`.
- [ ] In `devscene-flow-host/tests/test_loop_entry.py`, in the meta-row section, add two tests marked `@pytest.mark.usefixtures("_isolated_git")`, each over `walker = _plant_meta(tmp_path, " ", " ", " ")` with `_commit_index(tmp_path, _OPEN_INDEX)`:
  - `test_an_answered_commit_questions_park_starts_at_generate`: walk `walker.start("generate")`, then `walker.next("questions", "generate")` (a `Call` at `commit_questions`), then `walker.next("error", "commit_questions")`, and assert the result is an `Interrupt` with `(node, resume) == ("commit_questions", "commit_questions")`. Then call `_question(tmp_path, 1, "commit_questions", answered=True)` and assert `_decide(walker, tmp_path, _META_ROW) == StartLoop("generate")`.
  - `test_an_answered_questions_push_park_starts_at_generate`: the same walk to `commit_questions`, then `walker.next("committed", "commit_questions")` (a `Call` at `questions_push`), then `walker.next("push_held", "questions_push")`, asserting an `Interrupt` with `(node, resume) == ("questions_push", "questions_push")`. Then call `_question(tmp_path, 1, "questions_push", answered=True)` and assert `_decide(walker, tmp_path, _META_ROW) == StartLoop("generate")`.
