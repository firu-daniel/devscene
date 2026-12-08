### 2. A consumed review answer reads as pending again once the watcher archives it, because consumption is matched on the full path

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` (`## Review questions — every one parks` → **A resumed session.**) — "yields at least one complete pair whose answer file is named on no `Park answer consumed:` line"; and the **Re-dispatch with answers.** paragraph of `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` — "An answer file that line already names has been applied and changes nothing more."
**Class:** Wrong behaviour
**Failure:** If a reviewer leaves a question undecided after an answer and the run parks a second time, then on the next resume **A resumed session.** finds the first pair under `answered/`, sees that `<state_dir>/clarifications/<branch>/answered/answer_1.md` is not on the committed `Park answer consumed:` line (which lists `<state_dir>/clarifications/<branch>/answer_1.md`), treats it as pending, and passes the already-applied answer to the reviewer again.

The reviewer writes the answer-file paths into its `Park answer consumed:` line exactly as the ` Park answer:` clause gave them. At consumption time those are the **top-level** paths. After the session exits, the watcher moves every pair that was answered at launch to `<state_dir>/clarifications/<branch>/answered/` (`plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## Clarification channel — file format …` → **Consume-then-archive**). The autonomous fork's `<park_answer_lookup>` greps the directory recursively, so from then on the same pair comes back as `…/answered/question_1.md` + `…/answered/answer_1.md`.

The core's pending test asks whether that answer file "is named on" the consumed line. The archived path is not the string the line holds, so an answer that was consumed counts as unconsumed. Two paths lead there:

- **A second park.** The answer re-dispatch, or a B.2 / C2.2 re-dispatch after it, returns `questions` again. **Commit, then ask.** commits the index with its consumed line and parks. The watcher archives pair 1. On the next resume, B.1 / C2.1 sends pair 1 to the reviewer again alongside the new pair.
- **A session lost before the closing commit.** The reviewer's working-tree index already names the top-level path, but by the next resume the pair sits under `answered/`.

In both cases the reviewer meets an answer path its own line does not list. Its contract tells it to apply such an answer, which adds a duplicate finding and a duplicate readiness entry.

G.0 avoids this for Phase G because its test is presence-only: any `Park answer consumed:` line marks the index consumed. The review park's per-answer test needs an identity that survives the move. The answer file's name, `answer_<n>.md`, is that identity: `<n>` is unique across the branch directory **and** its `answered/` archive, and is never reused (the same section → **Question file:**).

**Fix:** match consumption on the answer file's name, not its full path, in the core and in both reviewers.

1. In `plugin/instructions/plan_orchestration_instructions_core.md` → `## Review questions — every one parks` → **A resumed session.**, replace the first bullet's tail

   ```
   yields at least one complete pair whose answer file is named on no `Park answer consumed:` line of the index's **committed version**.
   ```

   with

   ```
   yields at least one complete pair whose answer file's name, `answer_<n>.md`, ends no path on a `Park answer consumed:` line of the index's **committed version** — the name, because the watcher's archive moves the pair under `answered/` and its `<n>` is never reused.
   ```

2. In `plugin/agents/branch-reviewer.md` **and** `plugin/agents/skeptic-reviewer.md`, in the **Re-dispatch with answers.** paragraph, replace the closing sentence

   ```
   An answer file that line already names has been applied and changes nothing more.
   ```

   with the same sentence in both files, byte for byte:

   ```
   An answer file whose name, `answer_<n>.md`, ends a path that line already lists has been applied and changes nothing more, whichever directory it now sits in.
   ```

Leave every other sentence unchanged. `Park answer consumed:` and its trailing space stay in all three files, so `cli/test/review-questions-park.test.mjs` case (b) still holds without an edit.
