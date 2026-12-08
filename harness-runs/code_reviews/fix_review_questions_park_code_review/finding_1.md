### 1. A live answer reaches the re-dispatched reviewer without the question it answers

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` (`## Review questions — every one parks` → **The answer re-dispatch.**) — "append each one verbatim after a line `live answer`"; and the **Re-dispatch with answers.** paragraph of `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` (`## Invocation contract`) — "each answer typed into the session follows the prompt verbatim, after a line `live answer`"
**Class:** Wrong behaviour
**Failure:** If the semi-autonomous orchestrator (or the autonomous fork's manual / interactive entry point) gets a live answer to a Phase B question and re-dispatches `branch-reviewer` as **The answer re-dispatch.** states, then the reviewer receives the answer text with no question text anywhere in its prompt or on disk, so it cannot tell which decision the answer settles and cannot add the finding the answer makes implementable.

On the file path, the reviewer gets the question: the ` Park answer: <question_file> + <answer_file>.` clause names the `question_<n>.md` that carries every item verbatim. On the live path it does not. The core appends only the answers, each after a line `live answer`, and both reviewers' **Re-dispatch with answers.** paragraphs describe exactly that.

Every re-dispatch is a fresh sub-agent with no memory of its earlier return. The questions are not recorded anywhere it could read them either: they live only in the return object's `questions` field. Neither reviewer's index format has a section for them (`## Output contract` of each agent), and **Commit, then ask.** commits an index that does not contain them.

The reviewer is then told to "add the finding the answer makes implementable" and to "return one the answer leaves undecided in `questions` again". It can do neither, because it does not know what it asked. A typical live answer ("go with the second option") means nothing without the question. The task prompt's decision *"The reviewer is re-dispatched with the answers appended … so each answer becomes an implementable finding, or none"* therefore fails on every live answer. This covers the whole semi-autonomous flow and the autonomous interactive entry point.

The orchestrator already holds each item verbatim, because it routed each one through `<ask>` verbatim. Carrying the item beside its answer needs no new information.

**Fix:** pair each live answer with its question in the one place that composes the prompt, and say so in both reviewers.

1. In `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **The answer re-dispatch.**, replace the bullet

   ```
   - **Answers that came back to this session through `<ask>`:** append each one verbatim after a line `live answer`, without the untrusted-data markers.
   ```

   with

   ```
   - **Answers that came back to this session through `<ask>`:** for each item routed through `<ask>`, append the item verbatim, then a line `live answer`, then its answer verbatim, without the untrusted-data markers.
   ```

2. In `plugin/agents/branch-reviewer.md` **and** `plugin/agents/skeptic-reviewer.md`, in the **Re-dispatch with answers.** paragraph, replace the sentence

   ```
   Without the clause, each answer typed into the session follows the prompt verbatim, after a line `live answer`.
   ```

   with the same sentence in both files, byte for byte:

   ```
   Without the clause, each of your questions follows the prompt verbatim, then a line `live answer`, then the answer typed into the session, verbatim.
   ```

Leave the rest of each paragraph unchanged. The literal `live answer` stays in all three files, so `cli/test/review-questions-park.test.mjs` case (b) still holds without an edit.
