# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_4_plan.md` — the two orchestration forks keep three "remote-job skip" sentences that describe when Override K fires** (`.claude/context/plugin.md` → `## Writing agent prose`, *"Never paraphrase a wire literal or a cited anchor"*, and `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent`, the plugin-corpus rename sweep).
   Task 4 retitles `## Override K — remote-job QA skip (autonomous fork only)` and rewords each fork's opening "(K)" clause. Three more sentences in the same two files say when Override K applies, and they keep the job-only framing:
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` → the `## What this file does NOT redefine` list item opening "Phases A, A1.5, A2, B, C, C2, E, G, D bodies": "Override K replaces `### D.2`'s QA (Phase E) bullet when the recorded `## Run mode` block carries the remote-job skip".
   - `plugin/instructions/user_review_fixes_instructions_autonomous.md` → the Phase D paragraph: "Override K **replaces** its QA (Phase QA) bullet when the round's recorded `## Run mode` block carries the remote-job skip".
   - `plugin/instructions/user_review_fixes_instructions_autonomous.md` → the list item opening "Phases A, QA (incl. the E.0–E.4 loop": "when the recorded `## Run mode` block carries the remote-job skip".
   Neither Task 4's re-derivation grep (`'remote-job QA skip'`) nor the scope register's derivation entry A (`remote-job QA|remote-job clause|remote-job exclusion|…`) matches the string "remote-job skip". As a result, none of these three sentences appears as a register row or a Task 4 target.
   Override K's own trigger sentence keys on the recorded `remote-skipped: qa` line, so a fork reading the override still applies it. That is why this is graded Should Fix. The fix is to add the three sentences to Task 4's targets with "the headless-run skip" wording, and to widen derivation entry A's pattern with `remote-job skip`.

## Nice to Have

1. **Ordering of the `phases.qa` description edits** (`.claude/context/conventions.md` → `### The order files are created…`, item 1). Task 2 (`cli`) condenses `HarnessPhases.qa`'s doc comment from a schema description that Task 6 (`general`) writes later. This follows the configured layer order and changes no key shape, so no consumer reads ahead of its contract. Still, quoting the one shared sentence verbatim in both tasks would keep the four-place contract visibly aligned.
