# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix orders runs of tree guards and test files the fix neither creates nor edits** — refers to review finding #1. Offending file: `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review/finding_1.md`.
   The fix ends: "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs` and `npm test --workspace cli -- test/must-fix-triggers-corpus.test.mjs`. Both are tree guards whose `covers` include `plugin/agents/*.md`. Also run every other `treeGuards` test whose `covers` glob matches `plugin/agents/conventions-reviewer.md`." The fix edits only `plugin/agents/conventions-reviewer.md`, so it creates or edits neither test file. `unit_loop_core.md` → `## The test-run rule` point 4 says no finding fix names a test file the unit neither creates nor edits, and no plan names a tree guard the task neither creates nor edits: "the guard run is the loop's, never the plan's". Point 7 already selects these guards from the changed paths.
   **Class:** Wrong build
   **Failure:** If the fix loop's implementer follows `finding_1.md` as written, then it runs `test/must-fix-triggers-corpus.test.mjs`, `test/minimal-prose-corpus.test.mjs` and every other guard matching the path as instructions from the plan, which point 4 forbids.
   **Fix:** in `finding_1.md`, delete the sentences from "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`" through "matches `plugin/agents/conventions-reviewer.md`." Name no test run. Keep the note that the `C7` paragraph stays on one line and keeps the literal `check (18)`, because that is a constraint on the edit, not a test run.

2. **Finding 2's fix orders runs of tree guards the fix neither creates nor edits** — refers to review finding #2. Offending file: `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review/finding_2.md`.
   The fix ends: "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`, and also every other `treeGuards` test whose `covers` glob matches `plugin/agents/conventions-reviewer.md`." The fix edits only `plugin/agents/conventions-reviewer.md`. This breaches `unit_loop_core.md` → `## The test-run rule` point 4, as in item 1.
   **Class:** Wrong build
   **Failure:** If the fix loop's implementer follows `finding_2.md` as written, then it runs `test/minimal-prose-corpus.test.mjs` and the other matching guards as instructions from the plan, which point 4 forbids.
   **Fix:** in `finding_2.md`, delete the sentence "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`, and also every other `treeGuards` test whose `covers` glob matches `plugin/agents/conventions-reviewer.md`."

3. **Finding 3's fix orders runs of tree guards the fix neither creates nor edits** — refers to review finding #3. Offending file: `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review/finding_3.md`.
   The fix ends: "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs` and `npm test --workspace cli -- test/probe-becomes-test-corpus.test.mjs`. Both are tree guards whose `covers` name this file." The fix edits only `cli/templates/claude/context/conventions.md`. This breaches `unit_loop_core.md` → `## The test-run rule` point 4, as in item 1.
   **Class:** Wrong build
   **Failure:** If the fix loop's implementer follows `finding_3.md` as written, then it runs `test/minimal-prose-corpus.test.mjs` and `test/probe-becomes-test-corpus.test.mjs` as instructions from the plan, which point 4 forbids.
   **Fix:** in `finding_3.md`, delete the two sentences from "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`" through "whose `covers` name this file." Keep the constraints that the inline block name must not collide with the test's whole-line match and must not repeat a literal the test counts. Those are edit constraints, not test runs.

4. **Finding 4's fix orders runs of tree guards the fix neither creates nor edits** — refers to review finding #4. Offending file: `harness-runs/code_reviews/feat_conventions_minimal_prose_code_review/finding_4.md`.
   The fix ends: "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`, and also every other `treeGuards` test whose `covers` glob matches `plugin/agents/layer-implementer.md` (among them `test/workflow-park-point-corpus.test.mjs` and `test/direct-instruction-corpus.test.mjs`)." The fix edits only `plugin/agents/layer-implementer.md`. This breaches `unit_loop_core.md` → `## The test-run rule` point 4, as in item 1.
   **Class:** Wrong build
   **Failure:** If the fix loop's implementer follows `finding_4.md` as written, then it runs `test/minimal-prose-corpus.test.mjs`, `test/workflow-park-point-corpus.test.mjs` and `test/direct-instruction-corpus.test.mjs` as instructions from the plan, which point 4 forbids.
   **Fix:** in `finding_4.md`, delete the sentence that begins "Then run `npm test --workspace cli -- test/minimal-prose-corpus.test.mjs`, and also every other `treeGuards` test". Keep "Leave the entry section itself unchanged. It must stay byte-identical to the copies …", which is an edit constraint.
