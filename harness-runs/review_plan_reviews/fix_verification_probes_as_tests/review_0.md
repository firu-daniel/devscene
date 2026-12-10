# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 2's fix tells the implementer to run a tree guard the fix neither creates nor edits** — refers to review finding #2. Offending file: `harness-runs/code_reviews/fix_verification_probes_as_tests_code_review/finding_2.md`.
   The fix edits only `plugin/instructions/probe_route.md`, yet its closing paragraph reads: "Run `cli/test/probe-becomes-test-corpus.test.mjs` with `npm test --workspace cli -- test/probe-becomes-test-corpus.test.mjs` … That file is the tree guard whose `covers` includes `plugin/instructions/probe_route.md` … so `unit_loop_core.md` → `## The test-run rule` point 7 selects it." `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 4 says: "No plan names a tree guard the task neither creates nor edits … the guard run is the loop's, never the plan's". That rule binds code-review findings by name. The sentence is also wrong about the guards. `devscene.config.json` → `treeGuards` gives `plugin/instructions/probe_route.md` seven guards through the `plugin/**/*.md`, `**/*.md` and exact-path globs: `agent-return-schemas`, `commit-step-calls`, `diff-base-corpus`, `main-repo-resolution-corpus`, `no-container-home-paths`, `probe-becomes-test-corpus` and `untrusted-input-corpus`. Calling one of them "the tree guard" reads as a limit on point 7's guard run. Finding 1 handles the same case correctly: "This fix creates and edits no test file, so it runs no test file of its own. The tree guards … run under … point 7."
   **Class:** Wrong build
   **Failure:** If the fix-loop implementer follows `finding_2.md`'s closing paragraph, then it runs `cli/test/probe-becomes-test-corpus.test.mjs`, a test file its unit neither created nor edited. Point 4 of the test-run rule forbids that run. The paragraph also presents that one guard as the only guard covering `probe_route.md`, although six other guards cover it too.
   **Fix:** in `finding_2.md`, replace the sentences from "Run `cli/test/probe-becomes-test-corpus.test.mjs` with …" through "… point 7 selects it." with the wording Finding 1 uses: this fix creates and edits no test file, so it runs no test file of its own, and the tree guards whose `covers` glob reaches `plugin/instructions/probe_route.md` run under `unit_loop_core.md` → `## The test-run rule` point 7. Name no individual guard. Keep the instruction to keep the literal byte-identical. Leave the index, the readiness entry and the grade unchanged.

## Should Fix
_None._

## Nice to Have
_None._
