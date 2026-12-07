### 1. `UnitAnswers.notes_for` gives a retried implementer dispatch no answered escalation, and the pair is still archived

**File:** `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py` (`UnitAnswers.notes_for`) — "if kept.unit != label or pair.index in self._consumed:"
**Class:** Wrong behaviour
**Failure:** If the `implement` dispatch of a unit that has an answered escalation fails with `Failed("infra", …)` (a stall, a launch error or a run timeout) and GraphScene retries it, then the retried `layer-implementer` session's prompt has no `context_notes:` line. The drive still reports the pair on its `consumed:` line, so the watcher archives an answer the implementer that ran never saw.

**The problem.** `ClaudeExecutor.run` calls the prompt builder once per run (`devscene-flow-host/src/devscene_flow_host/host/claude_executor.py` → its rule, *"called exactly once per `run` before the launch … the builder must return the same agent prompt for a repeated run of the same dispatch"*). GraphScene re-runs the same dispatch on an infra failure below `max_attempts` (`graphscene/src/graphscene/engine/attempts.py` → *"`Failed("infra", reason)` on attempt `k` below `max_attempts` … is `Retry(node, k + 1, reason)`"*) and on `Failed("undelivered")` (`Redispatch`). For an iteration-0 implementer dispatch, `LoopPromptBuilder.__call__` calls `self._notes(unit_label(row, entry))`, which is `UnitAnswers.notes_for`. The first call renders the pair and appends its index to `self._consumed`. Every later call skips the pair because `pair.index in self._consumed` is true, so it returns `""`. So:

- the retried session never gets the ruling. It runs on the bare detail file, can return `blocker` on the same question, and parks the run again;
- `consumed()` still names the pair, `run_entry_loop` reports it on `LoopOutcome.consumed`, and the watcher archives it from the drive's `consumed:` line. The answer then leaves the clarifications directory, and no later drive can deliver it;
- `LoopPromptBuilder` breaks the `AgentPromptBuilder` contract it is passed under.

The suite pins the defect: `devscene-flow-host/tests/test_loop_prompts.py` → `test_an_answered_implement_escalation_reaches_the_units_first_implement_prompt_once` builds the same dispatch twice and asserts the second prompt is `_PLAIN_TASK_PROMPT`.

**Confirmed by a probe.** It used `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/unit_answers_retry_probe.py` on a `UnitAnswers` over the shipped `task_implementation` graph and one answered pair naming `Task 2`, then called `notes_for("Task 2")` twice. Output: `first call carries the answer: True`, `second call (a retry of the same dispatch) carries the answer: False`, `second call text: ''`, `consumed: (1,)`.

**Fix.**

1. In `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`, keep each label's rendered notes and return them unchanged on every later call for that label.

   In `UnitAnswers.__init__`, after `self._consumed: list[int] = []`, add:

   ```python
           self._rendered: dict[str, str] = {}
   ```

   Replace the body of `notes_for` with:

   ```python
       def notes_for(self, label: str) -> str:
           rendered = self._rendered.get(label)
           if rendered is not None:
               return rendered
           blocks: list[str] = []
           for kept in self._kept:
               pair = kept.pair
               if kept.unit != label or pair.index in self._consumed:
                   continue
               answer_text = read_pair_text(self._repo_root, pair.answer)
               template = loop_template(ANSWERED_ESCALATION_TEMPLATE)
               if UNTRUSTED_END_MARKER in kept.question_text or UNTRUSTED_END_MARKER in answer_text:
                   template = template.split("\n", 1)[0]
               blocks.append(
                   render_loop_template(
                       template,
                       {
                           _UNIT_TOKEN: label,
                           "question_path": pair.question,
                           "answer_path": pair.answer,
                           "question_text": kept.question_text.removesuffix("\n"),
                           "answer_text": answer_text.removesuffix("\n"),
                       },
                   )
               )
               self._consumed.append(pair.index)
           text = "\n".join(blocks)
           self._rendered[label] = text
           return text
   ```

2. In the same module's docstring, under *"The rule:"*, add these lines right after the `notes_for(label)` bullet's last line (*"… A pair file's text goes in less one trailing newline."*), as part of that bullet:

   ```
     Every later call for the same label returns the text the first call returned, so a retried or
     redispatched implementer dispatch is given the same agent prompt (`host/claude_executor.py` →
     `AgentPromptBuilder`).
   ```

3. In `devscene-flow-host/tests/test_loop_prompts.py`, rename `test_an_answered_implement_escalation_reaches_the_units_first_implement_prompt_once` to `test_an_answered_implement_escalation_reaches_every_build_of_the_units_implement_prompt`. Replace its `assert second == _PLAIN_TASK_PROMPT` with `assert second == first`. Keep `assert answers.consumed() == (1,)`, which still holds: the index is recorded once.

Verification: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_prompts.py`, the one test file this fix edits. The full suite runs in the Run gates phase.
