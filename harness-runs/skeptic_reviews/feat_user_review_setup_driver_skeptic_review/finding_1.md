### 1. A round resumed after the screen hands off without screening the new answer or an edited review

**File:** `devscene-flow-host/src/devscene_flow_host/host/setup_run.py` (`run_setup`) — "if any(setup_origin(pair) == (graph.flow, saved.node) for pair in pairs):" and "elif isinstance(saved, Call):"
**Class:** Wrong behaviour
**Failure:** If the run driver resumes a round from an answered `check_tree` park, then it hands off at `R1` with the answer, and any review file edited while the run was parked, never screened for prompt injection.

In `cli/templates/scripts/flows/user_review_setup.graph.json` the screen ends at `commit_rescreened`, the last node that calls the screen script's `plan`. Three nodes follow it: `mark_screened`, `commit_marked` and `check_tree`. Each parks with `"resume"` set to itself. On an answered park `run_setup` continues the saved walk at that node, so the walk goes on to `setup_done` and never calls `plan` again. A walk saved as a `Call` at one of these nodes (a killed drive) is continued the same way.

The engine session does not make up for it. Its prompt carries `THE RUN DRIVER STARTED THIS ROUND`, on which `plugin/commands/branch-start-user-review-fix-autonomous.md` skips the prompt-injection screen. So this launch screens nothing.

This breaks two stated rules:

- The task prompt, under **Done when**: "The screen covers the task prompt, every review file and every clarification answer. An unsafe file parks the round before any other agent is dispatched."
- `plugin/instructions/prompt_injection_screen.md` → `## Where and when it runs`: "Run the screen at **every** launch, a resume included".

With the setting off, the engine session screens at every launch, so the gap exists only on a driven round. It is easy to reach: the `check_tree` question asks the person to work in the run's working copy and then answer. A review file is usually untracked at that point, so `check_tree` does not see an edit to it either.

**Proof.** A probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_tree_resume.py`, used the harness of `tests/test_user_review_setup_drive.py`. Each case parked a round on a modified source file, put the file back, answered, and drove again with the reviewer set to answer `UNSAFE`:

| While parked | The resumed drive | Files screened | Questions |
|---|---|---|---|
| answered `Discarded` | `consumed: 1`, `next: R1` | none | `question_1.md` only |
| answered `Discarded <!-- hidden -->`, which the script's own scan refuses | `consumed: 1`, `next: R1` | none | `question_1.md` only |
| the review rewritten to hold `<!-- hidden -->` | `consumed: 1`, `next: R1` | none | `question_1.md` only |

In every case the ledger still held only the review's original hash.

A second probe removed the saved walk before the resume, so that `run_setup` took its `start_run` branch, which is what the fix below does. The plain answer was screened and the drive handed off at `R1`. The answer holding `<!-- hidden -->` parked with a new question. An edit to a tracked review was screened, committed as `chore: Commit re-screened input edit for feat_x`, and handed off.

**Fix:** on the `user_review` engine, start again from the graph's start when the saved walk stands at a node after the screen. Earlier nodes check before they act, and a file whose hash is recorded is not dispatched again. Leave the graph as it is: `tests/core_agreement.py` → `function-park-resumes` requires each park to resume at its own node. Leave the `task` engine as it is.

- [ ] In `host/setup_run.py`, beside the other constants, add:

  ```python
  # The user-review graph's nodes after the screen's last `plan` call.
  AFTER_SCREEN_NODES: Final = frozenset({"mark_screened", "commit_marked", "check_tree"})
  ```

- [ ] Add the helper:

  ```python
  def _starts_over(request: SetupRequest, node: str) -> bool:
      return request.engine == USER_REVIEW_ENGINE and node in AFTER_SCREEN_NODES
  ```

- [ ] In `run_setup`, change the answered-pair arm and the `Call` arm. The arms between and around them stay as they are, so an unanswered park still parks:

  ```python
          if any(setup_origin(pair) == (graph.flow, saved.node) for pair in pairs):
              if not _starts_over(request, saved.node):
                  outcome, continuing = saved.resume_outcome, True
  ```

  ```python
      elif isinstance(saved, Call):
          continuing = not _starts_over(request, saved.node)
  ```

- [ ] In the same module's docstring, extend the two entry rules, the answered `Interrupt` at a `FunctionNode` and the saved `Call`: on the `user_review` engine, at a node of `AFTER_SCREEN_NODES`, the walk is `start_run` from the graph's start, so that the answer and any edit made meanwhile are screened.
- [ ] In `devscene-flow-host/README.md` → **A user-review round's start.**, add this bullet after the one opening "A walk parked at a function node":

  ```
  - A walk saved at `mark_screened`, `commit_marked` or `check_tree` starts again from the graph's start, once its park is answered or after a killed drive, so the screen covers the answer and any file edited meanwhile.
  ```

- [ ] In `devscene-flow-host/tests/test_setup_run.py` → `test_an_answered_modified_tree_runs_the_check_again`, replace the last assertion and its comment, "The walk continued at `check_tree`, so the screen did not run again.", with one that the screen script was called again: `assert len(screen_record(_records(tmp_path))) > len(screened)`. Add a case that saves a `Call` at `check_tree` and asserts that the next drive calls the screen script's `plan`.
- [ ] In `devscene-flow-host/tests/test_user_review_setup_drive.py`:
  - In `test_a_modified_source_file_parks_after_the_screen_until_it_is_put_back`, also assert that the resumed drive's `screened` is `[f"{_PAIRS}/answer_1.md"]`.
  - Add a case where the answer is `Discarded <!-- hidden -->`: the resumed drive answers `stopped: park` and dispatches no agent.
  - Add a case where the untracked review is edited while parked: the resumed drive screens the review and the answer.
  - Update the module docstring's rule on a modified source file to say that the answer is screened on the resume.

Run only those two test files, each through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`.

**Deviations from plan:** The unsafe-answer case expects `stopped: park` followed by `consumed: 1`, not `stopped: park` alone: `commands/run_driver.py` prints the consumed indices on a park too, and the answered `check_tree` pair is consumed.
