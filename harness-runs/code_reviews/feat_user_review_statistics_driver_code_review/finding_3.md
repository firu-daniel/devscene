### 3. Override D's trigger carries an aside about the run driver that changes nothing the session does

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`### Override D — commit the post-user-review statistics file in Phase D (autonomous fork only)` → **Trigger / ordering.**) — "— as it is after the run driver updated the file —"
**Class:** Broken contract
**Failure:** If the fixes fork's engine session loads `plugin/instructions/user_review_fixes_instructions_autonomous.md`, then it reads "— as it is after the run driver updated the file —", which changes nothing it does.

The session's action depends only on `R5s` being resolved: it then skips D.1, this commit and the flip. Who resolved `R5s`, whether the run driver or an earlier session, makes no difference to that action. The aside explains the rule instead of stating one. That is a **Prose volume** addition to an instruction file.

The precedent this override mirrors does without it. `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `### Override D` → **Trigger / ordering.** reads "Where `Ds` is already resolved, skip D.1, this commit and the flip."

**Fix:** delete the aside, dashes included, so that the sentence reads:

```
Where `R5s` is already resolved, skip D.1, this commit and the flip.
```

No instruction replaces it. This fix edits no test file, so it runs no test. The tree guards its change selects, per `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, still apply.
