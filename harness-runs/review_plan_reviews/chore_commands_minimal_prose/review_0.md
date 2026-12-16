# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix runs a test file it neither creates nor edits** — refers to review finding #1. File: `harness-runs/code_reviews/chore_commands_minimal_prose_code_review/finding_1.md`.
   The closing paragraph of the `**Fix:**` says: "That test file is the only test this fix runs, as one plain foreground command from the repository root: `npm test --workspace cli -- test/conventions-provenance-line.test.mjs`." The fix edits only `plugin/commands/analyze.md`. It neither creates nor edits `cli/test/conventions-provenance-line.test.mjs`, and that file is not a `treeGuards` entry in `devscene.config.json`. `unit_loop_core.md` → `## The test-run rule` points 1 and 4 forbid a finding fix to name such a run. The sentence "That test file is the only test this fix runs" also limits the unit's test runs, and point 4 says no plan sentence of that kind cancels point 7's tree-guard run. `plugin/commands/analyze.md` matches the `covers` globs of several registered guards (`plugin/**/*.md`, and `test/minimal-prose-corpus.test.mjs` on `plugin/commands/analyze.md`).
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_1.md` as written, then it runs `npm test --workspace cli -- test/conventions-provenance-line.test.mjs`, a test file the unit neither created nor edited, which `## The test-run rule` point 1 forbids.
   **Fix:** In `finding_1.md`, replace the sentence "That test file is the only test this fix runs, as one plain foreground command from the repository root: `npm test --workspace cli -- test/conventions-provenance-line.test.mjs`." with "The fix edits no test file." Keep the preceding sentences, which name the pinned phrases the edit must not touch. Change nothing in the index.

## Should Fix
1. **Finding 2's "so it runs no test" reads as cancelling the tree-guard run** — refers to review finding #2. File: `harness-runs/code_reviews/chore_commands_minimal_prose_code_review/finding_2.md`.
   The fix closes with "The fix edits no test file, so it runs no test." The edit lands in `plugin/commands/branch-implement-plan-semi-autonomous.md`. That path matches the `plugin/**/*.md` `covers` glob of several registered tree guards, which the loop runs under `## The test-run rule` point 7. Point 4 says a plan sentence limiting a unit's test runs never cancels that run, so the loop is unaffected. The sentence is still inaccurate. It is not a Must Fix because the loop's guard run does not depend on it.
   **Fix:** In `finding_2.md`, shorten the sentence to "The fix edits no test file."

## Nice to Have
1. **The index has no intentional-divergence call-out section** — Structure. File: `harness-runs/code_reviews/chore_commands_minimal_prose_code_review.md`.
   The index format (`plugin/samples/sample_code_review.md`) closes with `## Out of scope / verified-OK (intentional divergences / call-outs)`. That section is empty when `phases.parity` is `false`, which holds here. No parser keys off it, so its absence breaks nothing.
   **Fix:** Optionally append the section heading after `## Must Fix`, with a one-line note that `phases.parity` is `false`.
