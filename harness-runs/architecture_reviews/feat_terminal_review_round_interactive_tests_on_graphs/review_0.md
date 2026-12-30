# Architecture review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_25_plan.md` — a Verification bullet asks for a gate leg.** Rule: `plugin/instructions/unit_loop_core.md` → `## The test-run rule` points 1 and 4.
   `commands.test` is `bash scripts/test.sh`, which runs `scripts/run-gates.sh`. That script's leg `3g` is exactly `npm run validate:graphscene-schema`. Point 4 bars a plan from naming a gate the configured test command runs; the legs run once, in the Run gates phase. Editing `package.json` does not make the leg the unit's own test file. Confirmed by reading both scripts; the command was not run.
   **Raised against:** "`npm run validate:graphscene-schema` passes."
   **Must hold:** No Verification bullet of the task asks the unit to run a gate leg.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 25's bullet "`npm run validate:graphscene-schema` passes", then the unit runs gate leg `3g`, which the test-run rule forbids outside the Run gates round.
   **Fix:** Replace the bullet with a read of the edited file: the `validate:graphscene-schema` line of `package.json` holds `-d cli/templates/scripts/flows/user_review_interactive_tests.graph.json` once, directly after the entry of `user_review_ui_test_plan.graph.json`. Leave the validation itself to the Run gates phase.

2. **`task_22_plan.md` — the cut removes a literal that a `cli` suite matches, and no task changes that suite.** Rule: `.claude/context/plugin.md` → `## Writing agent prose` → **Never paraphrase a wire literal or a cited anchor.** ("a string a script or another agent matches" is carried byte-for-byte).
   Task 22 takes the reading of answered pairs out of `<escalate>` / `<ask>`, and Task 20 says outright that "Task 22 removes the paragraph that holds" the markers citation. That same **On resume** paragraph of `plugin/instructions/user_review_fixes_instructions_autonomous.md` holds the sentence "Never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone." `cli/test/run-gates-park-answer.test.mjs` holds it as `PHASE_G_NO_READ`, and case `(g) the user-review fork forbids opening a Phase G answer` requires it under the heading ``### `<escalate>` / `<ask>` — the clarification reroute``. No task lists that suite as a target. It is not in `treeGuards` either, so the unit's own runs would not show the failure. Confirmed by reading the suite and the fork; the suite was not run.
   **Raised against:** "`<escalate>` and `<ask>` lose the dev server and the reading of answered pairs: no step reads a pair, and every one stays where it is."
   **Must hold:** After the task, the fork and `cli/test/run-gates-park-answer.test.mjs` agree on the Phase G no-read sentence and on the heading it stands under.
   **Class:** Broken contract
   **Failure:** If the implementer follows Task 22's "lose the dev server and the reading of answered pairs" and removes the paragraph, then case (g) of `cli/test/run-gates-park-answer.test.mjs` fails with "the Phase G no-read passage not found".
   **Fix:** In `task_22_plan.md`, add to the bindings bullet that the sentence "Never open, quote or summarise a Phase G pair's `answer_<n>.md`: tell the pair's origin from its `question_<n>.md` alone." stays byte-identical under the unchanged heading ``### `<escalate>` / `<ask>` — the clarification reroute``, while the rest of the paragraph goes. If the sentence is to go too, because the session then reads no pair at all, add `cli/test/run-gates-park-answer.test.mjs` to Task 20's Targets instead, with Work that drops case (g), its helper, its samples and the header's clause on it, so that the `cli` change lands in the `cli` task ahead of Task 22.

## Nice to Have
- **`task_25_plan.md` — `schemas/README.md` also lists graphs the schema check validates**, every `user_review_*` graph among them, and is neither a target nor a row of the scope register. The list already leaves out most task graphs, so nothing fails. Add the new graph there beside the `docs/development.md` edit.
