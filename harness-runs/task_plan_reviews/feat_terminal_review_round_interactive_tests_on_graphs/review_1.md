# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_22_plan.md` — the fixes fork keeps a sentence only because a test matches it**
   Task 22 cuts the reading of answered pairs from the fork and says "no step reads a pair". It then keeps one sentence about those pairs, and the only reason it gives is that a `cli` test matches it. No reader is named who would do something different without the sentence.
   This repeats an entry of `harness-runs/lessons.md` → `## Agent prose`: "**A plan that keeps a sentence under the minimal-prose bar names the reader who would reach the wrong answer without it; "shared", "pinned" or "never edit" is not a reason.** _(taught by: chore_writer_agents_minimal_prose)_".
   Round 0 of this review offered keeping the sentence as an alternative. That alternative was wrong, because it does not pass this entry. The second option of architecture-reviewer 2's round 0 fix does pass it, and it also meets that finding's own "Must hold": the fork and the suite agree.
   **Raised against:** "One sentence of the **On resume** paragraph stays byte for byte, because a test of the `cli` layer matches it"
   **Must hold:** The fork keeps no sentence whose only stated reason is a test that matches it, and every existing test that reads the fork passes once Task 22 has landed.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 22's "One sentence of the **On resume** paragraph stays byte for byte, because a test of the `cli` layer matches it", then `plugin/instructions/user_review_fixes_instructions_autonomous.md` keeps "Never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone.", which changes nothing its session does, since no step of the fork reads a pair.
   **Fix:** Change two task files.
   - `task_22_plan.md`: in the bindings bullet, drop the exception, so that the whole **On resume** paragraph goes. Drop the Verification bullet on the kept sentence. In `**Depends on:**`, say that Task 20 also lets this file drop the Phase G no-read sentence.
   - `task_20_plan.md`: add `cli/test/run-gates-park-answer.test.mjs` to `### Targets`. Within the last Work bullet, so that the count stays at five, remove case `(g) the user-review fork forbids opening a Phase G answer`, `PHASE_G_NO_READ`, `FIXES_CARRIER`, `assertReviewForkForbidsReading` and its samples, and the header's words on that check. Reduce the closing case on a fork that binds `none` to the lookup check, or remove it where the `none` sample already proves the same. Case (d) and the checks on the core and the agents stay. The Goal names this suite too.

## Should Fix
- **Story index, `## Scope register`** — the predicate is given as quoted verbatim but reads "the fixes of a failed round included". The task prompt has "the fixes of a failed test round included".
- **Story index, `## Scope register`** — no derivation entry reaches `schemas/README.md` or `cli/README.md`. `schemas/README.md` lists every shipped `user_review_*` graph and will leave out the new one. No step fails because of it. A further entry that reaches both files: `git grep -l "user_review_ui_test_plan" -- cli/README.md schemas docs plugin cli/templates README.md ARCHITECTURE.md`. Give each file it newly reaches a row, as `change` or as `no-change` with its reason.
- **`task_12_plan.md`** — Task 17 depends on a stand-in "that commits a fix with every changed file, as the real commit wrapper does for `--unit review_item`". Task 12 says only that the fix and its layer review are committed with the finding's tick. State that stage set in Task 12 too.
