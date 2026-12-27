### 3. Step 3 of the session's part gains a statement that asks for nothing

**File:** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` (`## The session's part`, step 3) — "the round is done up to the implemented fixes."
**Class:** Broken contract
**Failure:** If the round's session loads `user_review_fix_plan_writing_instructions_autonomous.md`, then it reads "the round is done up to the implemented fixes", which changes nothing it does.

This branch adds the clause to step 3. The section's opening already says that the flow host takes every step of the round up to the implemented fixes. What the session does at this point is in the rest of the step: take the round's number, resolve the two paths, and go to the calling command's step for the rest of the round.

**Fix:** in step 3, replace

```markdown
3. **On `action: done` with a `next:` line**, the round is done up to the implemented fixes. Take the round `<n>` from the first line of
```

with

```markdown
3. **On `action: done` with a `next:` line**, take the round `<n>` from the first line of
```

The rest of the step stays as it is.
