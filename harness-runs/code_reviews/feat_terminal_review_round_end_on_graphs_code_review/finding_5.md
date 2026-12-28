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
