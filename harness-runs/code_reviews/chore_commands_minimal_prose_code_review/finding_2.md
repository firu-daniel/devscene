### 2. The rewritten `## Context` of `branch-implement-plan-semi-autonomous.md` adds a sentence that repeats step 4

**File:** `plugin/commands/branch-implement-plan-semi-autonomous.md` (`## Context`) — "The phases, their gates and their caps are the core's, which step 4 enters through the fork."
**Class:** Broken contract
**Failure:** If the semi-autonomous orchestrator loads `branch-implement-plan-semi-autonomous.md`, then it reads "The phases, their gates and their caps are the core's, which step 4 enters through the fork.", which changes nothing it does.

Task 4 replaced the old phase-by-phase bullet list with a new `## Context` paragraph. Its second sentence is text this change adds to a command file. It gives the reader no step, fact or edge case that step 4 does not already state: step 4 says "**The canonical loop for every phase — `A → A1.5 → A2 → B → C → C2 → E → G → D` — is `plan_orchestration_instructions_core.md`** … Enter through the fork; do not duplicate or reinterpret any of the three here." With the sentence deleted, the orchestrator still enters through the fork at step 4 and still takes every phase, gate and cap from the core. Under the plugin's minimal-prose bar, a sentence a change adds to a command file beyond what its reader must do is a Must Fix (`.claude/context/plugin.md` → `## Writing agent prose`; the calibration row in `finding_grades.md` → `## Calibration`).

**Fix:** delete that one sentence, so that the paragraph reads:

```markdown
This is the **semi-autonomous** variant of `/devscene:branch-implement-plan`: it runs every phase of the plan without supervision and stops at Phase D for the user's hands-on review.
```

Change nothing else in the file. No test pins the deleted sentence. The fix edits no test file.
