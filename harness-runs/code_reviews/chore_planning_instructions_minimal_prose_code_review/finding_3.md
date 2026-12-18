### 3. Both cores gain a QA-skip reporting sentence that `### D.2 Done summary` already states

**File:** `plugin/instructions/plan_orchestration_instructions_core.md` (`## Phase E — QA testing`, first paragraph) and `plugin/instructions/user_review_fixes_instructions_core.md` (`## Phase QA — UI-test augment + QA loop`, first paragraph) — "Report each in its own `### D.2 Done summary` wording, never in another's"
**Class:** Broken contract
**Failure:** If the orchestrator loads `plan_orchestration_instructions_core.md`, then it reads "Report each in its own `### D.2 Done summary` wording, never in another's: a missing index is this flow's own finding, the gate a repository-level exclusion that holds for every branch …", which changes nothing it does.

The branch rewrote the skip paragraphs of both phases into one, and the new paragraph ends with this sentence. Everything in it is stated where the summary is written:

- `### D.2 Done summary` in both cores now opens its bullet list with "Never report one arm in another's words."
- Its QA bullet gives each skip its own wording, and says that where the recorded block carries the execution-environment skip "this bullet is replaced by the driving fork's wording for it".

What remains is the explanation of why the arms differ, which is the argument for the rule.

**Fix:** delete the sentence from each file. The paragraph then ends at "do not fail."

In `plan_orchestration_instructions_core.md`, delete:

```markdown
 Report each in its own `### D.2 Done summary` wording, never in another's: a missing index is this flow's own finding, the gate a repository-level exclusion that holds for every branch, and the execution-environment skip takes the driving fork's wording.
```

In `user_review_fixes_instructions_core.md`, delete:

```markdown
 Report each in its own `### D.2 Done summary` wording, never in another's: `no_ui` is the writer's own finding, the gate a repository-level exclusion that holds for every branch, and the execution-environment skip takes the driving fork's wording.
```

Keep "note which one fired": it is what lets D.2 pick the arm.
