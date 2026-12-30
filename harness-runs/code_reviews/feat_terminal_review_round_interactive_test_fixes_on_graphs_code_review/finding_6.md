### 6. `plugin/instructions/README.md` still lists autonomous forks

**File:** `plugin/instructions/README.md` — "A **fork** adapts a core to supervised, semi-autonomous or autonomous operation"

The branch deleted `plugin/instructions/user_review_fixes_instructions_autonomous.md`, the last fork of an autonomous flow, and `docs/instruction-files.md` now says "No autonomous fork is left". This README still tells a contributor that a fork can adapt a core to autonomous operation.

**Fix:** change the bullet to:

```markdown
- A **fork** adapts a core to supervised or semi-autonomous operation and states only what the mode changes. An autonomous flow has none: the flow host takes its steps.
```
