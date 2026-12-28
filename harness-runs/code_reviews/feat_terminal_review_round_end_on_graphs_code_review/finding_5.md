### 5. The interactive tests' fork still limits a rule to the time "Before Phase D"

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`### `<escalate>` / `<ask>` — the clarification reroute`, the **On resume** paragraph) — "Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`"; and `cli/test/run-gates-park-answer.test.mjs` (`PHASE_G_NO_READ`)

The fork now covers the interactive tests alone and says that Phase D is the flow host's. The session never reaches a Phase D, so the condition limits nothing. The rule holds for the whole of the session's part.

`cli/test/run-gates-park-answer.test.mjs` holds the sentence word for word, so both change together.

**Fix:**

1. In the fork, replace

   ```
   Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`
   ```

   with

   ```
   Never open, quote or summarise a Phase G pair's `answer_<n>.md`
   ```

2. In `cli/test/run-gates-park-answer.test.mjs`, make the same change at the start of the `PHASE_G_NO_READ` string.

**Verification:** `npm test --workspace cli -- test/run-gates-park-answer.test.mjs`

**Deviations from plan:**

- The `cli` layer did step 2 only; step 1 is in the `plugin` layer's path, which the readiness tag runs next, before the one commit. After the `cli` step the verification command fails in one case, `(g) the task flow and the user-review fork forbid opening a Phase G answer`, with "the Phase G no-read passage not found" in `plugin/instructions/user_review_fixes_instructions_autonomous.md`; every other case passes. The claim that the file passes with both halves in place rests on reading until step 1 lands: the `plugin` layer has to rerun the verification command.
- The `plugin` layer did step 1 and reran the verification command with both halves in place: every case passes, `(g)` included. The claim above no longer rests on reading.
