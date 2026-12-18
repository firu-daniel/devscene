### 1. The `<escalate>` row sends a dispatch-cap halt to a core that states none

**File:** `plugin/instructions/mode_contract.md` → `## Binding vocabulary`, the `<escalate>` row — "A `MAX_TOTAL_DISPATCHES` halt goes where your own core says."

**Grade:** Should Fix. The fork that states this cap is already open in the session that hits it, so no step was shown to go wrong.

**Problem.** The shortened row says the reader's own core decides where a `MAX_TOTAL_DISPATCHES` halt goes. That is true for three of the four families and false for the fourth, user-review fix-plan writing:

- Its core, `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`, says: "**Safety scaffolding is your fork's to state, not this core's.** This core states no dispatch counter". It never mentions the cap.
- Its autonomous fork, `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`, sets `MAX_TOTAL_DISPATCHES = 24` and routes the halt in two places: its `<escalate>` row ("It also covers this fork's own `MAX_TOTAL_DISPATCHES` cap hit") and `## Safety scaffolding (delta — the core states none)`.

The row on `origin/dev` covered this case: it said families 3 and 4 route the cap through their escalation path, and cited that fork's `## Safety scaffolding (delta — the core states none)`. The cut dropped the edge case, and the task prompt's `## Constraints` keeps every edge case.

**Symptom.** An autonomous fix-plan session that hits its cap and reads this row opens its core for the route and finds none. The row also names no other place to look.

**Proof.** `grep -rn 'MAX_TOTAL_DISPATCHES' plugin/instructions` returns the three other cores (`plan_orchestration_instructions_core.md`, `task_plan_writing_instructions_core.md`, `user_review_fixes_instructions_core.md`), each stating its own halt, and no line of `user_review_fix_plan_writing_instructions_core.md`. This was confirmed by reading and that search; no run was driven to the cap.

**Fix.** In that row, replace

> A `MAX_TOTAL_DISPATCHES` halt goes where your own core says.

with

> A `MAX_TOTAL_DISPATCHES` halt goes where your own core says, or your fork where the core states no cap.

Change nothing else in the row.

**Verification:**

- `grep -n 'or your fork where the core states no cap' plugin/instructions/mode_contract.md` prints the `<escalate>` row.
