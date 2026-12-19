# Review plan meta-review — iteration 3

## Should Fix
1. **Finding 1's Scope leaves out a case its own fix does not repair** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_docs_target_list_skeptic_review/finding_1.md`.
   The **Scope.** paragraph says "Two cases are not repaired": a document new to the branch, and a branch ref still locked. Step 1 of the fix adds a third: "Where you cannot read the whole output, leave the file as it is." An existing document too long for one `git show` output then stays changed, so a PAUSE is still not honoured. This is not a Must Fix because the fix block itself is right: it does not name that document in step 2's commit, and step 3 logs its path.
   Confirmed by reading only; the probe behind the **Proof.** table has no such case.
   **Fix:** in `finding_1.md`, add this case to the **Scope.** list and change "Two cases" to "Three cases". The fix block needs no edit.
