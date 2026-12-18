# Review plan meta-review — iteration 0

## Should Fix

1. **A second comment quoting a sentence this branch deleted is not in the review** — refers to review finding #8 (missed instance of the same class; would be a new finding file beside `finding_8.md`).
   `plugin/hooks/allow-qa-credentials-read.sh`, header paragraph "WHY IT EXISTS, AND WHOSE READ IT IS", says `instructions/qa_test_instructions.md` states that the flow "does **not** parse the keys or pass them in". This branch replaced that sentence, in the **Where `test_credentials` come from.** paragraph, with "Never read them, check for them or pass them." The quote no longer resolves. It is a code comment, so it is not a Must Fix (`finding_grades.md` → `## Never a Must Fix on its own`).
   Found with `bash scripts/scratch-run.sh harness-runs/scratch/meta_review_probe.py`, which lists quoted strings that were in a changed plugin file at the merge base with `origin/dev` and are in no plugin file at `HEAD`, then confirmed by reading both files.
   **Fix:** add a Should Fix finding, with its index pointer and readiness entry _(layer: plugin)_, that updates the quote in the comment to the new sentence and changes no code.

## Nice to Have

1. **The decision record quotes a replaced sentence** — refers to review finding #8 (same class).
   `docs/typecheck-key-decision.md` quotes "Run each configured string exactly as written" from the `<app_root>` row of `plugin/instructions/user_review_fixes_instructions_autonomous.md`. The row now says "run every configured `commands.*` string from `$REPO_ROOT`, exactly as written". The document records a past decision, and no step in it fails.

2. **`<k>` is used only by another row of the same table** — refers to review finding #2 (`finding_2.md`).
   In `plugin/instructions/plan_review_rounds.md`, `<k>` appears only in its own row and in the `<iteration>` row's "In the fix-plan loop it is the round index `<k>`". The finding's fix says to delete two rows "and nothing else", which is correct as written. Dropping `<k>` as well would also need that sentence changed.

3. **The bullet finding 1 deletes is still alluded to below the list** — refers to review finding #1 (`finding_1.md`).
   After the fix, `plugin/instructions/mode_contract.md` → "Do not delete the pointer." still names the clean-tree invariant under "any entry above", although no entry then names it. The instruction itself stays correct, because three shared modules still point at that heading.
