### 2. The round's command restates the Phase QA split the core already states

**File:** `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Steps`, step 7 — "With it `true`, Phase QA always updates the UI-test plan (QA.0), in a headless round too"
**Class:** Broken contract
**Failure:** If the engine session loads `plugin/commands/branch-start-user-review-fix-autonomous.md`, then it reads "With it `true`, Phase QA always updates the UI-test plan (QA.0), in a headless round too; only its QA run (QA.1+) is skipped in a headless round.", which changes nothing it does.

Step 7 sends the session to the fixes fork and its core, and ends "Do not duplicate or reinterpret any of it here." The core owns this behaviour: `plugin/instructions/user_review_fixes_instructions_core.md` → `### QA.0 Update the UI-test plan` says "Run this step in a headless round too, and when `R4` is `[-]`", and `### QA.1+ Run the QA loop (Phase E, E.0–E.4)` states when the QA run is skipped. The added sentence is a second owner of that rule. `harness-runs/lessons.md` → `## Agent prose` requires a new behaviour to be stated once, in the section that decides it.

**Fix:** delete this sentence from step 7, with the space before it, and put nothing in its place:

```
With it `true`, Phase QA always updates the UI-test plan (QA.0), in a headless round too; only its QA run (QA.1+) is skipped in a headless round.
```

The text then reads, as before the branch: "**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.** Phases A, G and D run either way."
