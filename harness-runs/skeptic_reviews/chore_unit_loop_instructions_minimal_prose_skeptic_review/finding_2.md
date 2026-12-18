### 2. A core quotes a rule (5) sentence that `mode_contract.md` no longer carries

**File:** `plugin/instructions/mode_contract.md` → `## (5) A core may cite another core` — "A binding that core declares for a section you never run is not a stop condition."

**Grade:** Should Fix. The new sentence means the same as the old one, so a reader of either file still acts correctly.

**Problem.** `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`, in the paragraph opening "**`<app_root>` is declared here, not consumed here.**", quotes rule (5) in italics:

> (Rule (5)'s narrowing — *a binding the **cited** core declares for sections the citing flow never executes is not a stop condition* — is **not** what applies: …)

On `origin/dev`, rule (5) carried that sentence word for word; the quotation only adds bold to "cited". Task 6 reworded it, so the quoted text is no longer in the file it is quoted from. The task prompt requires the opposite, in `## Done when`: "Every string, field name and cited heading another file quotes from the files in scope is still present in them, byte-identical."

The code review's quotation probe did not report this one.

**Symptom.** Searching `mode_contract.md` for the rule the core quotes finds nothing.

**Proof.**

- `git show origin/dev:plugin/instructions/mode_contract.md | grep -c 'a binding the cited core declares for sections the citing flow never executes is not a stop condition'` prints `1`.
- The current `## (5)` section holds only the reworded sentence, and no other line of the file carries the old one.

**Fix.** Restore the quoted words in `mode_contract.md`, the file in this branch's scope. Leave the core as it is. Replace the paragraph under `## (5) A core may cite another core` with:

> When a core sends you to another core's section, run it there under your own fork's bindings; a binding the cited core declares for sections the citing flow never executes is not a stop condition.

**Verification:**

- `grep -c 'a binding the cited core declares for sections the citing flow never executes is not a stop condition' plugin/instructions/mode_contract.md` prints `1`.
- `git diff HEAD --stat -- plugin/instructions/user_review_fix_plan_writing_instructions_core.md` prints nothing.
