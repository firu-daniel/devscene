### Task 1 — Loosen the Phase G no-read pin to the sentence that stays

**Goal:** Case (g) of `cli/test/run-gates-park-answer.test.mjs` pins two sentences in three forks. Task 7 cuts the second one, because it explains a later phase and gives no instruction. Pin only the first, so the case passes on today's text and on the text Task 7 leaves.

**Where this task stops.** It edits no file under `plugin/`. Task 7 makes the cut.

### Targets

- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] In case (g), set `noRead` to exactly this one sentence, dropping the one after it:
  ``Before Phase D, never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone.``
- [ ] In the file's header comment, end the first paragraph's rule after `reads a Phase G answer`, dropping `, and Phase D's clarification digest is the one later reader`.

**Verification:**

- The edited file passes through the single-file command, `npm test --workspace cli -- test/run-gates-park-answer.test.mjs`, with the plugin files unchanged.
- The case still checks the same three sections: the planning fork, the fix-planning fork and the user-review-fixes fork.
