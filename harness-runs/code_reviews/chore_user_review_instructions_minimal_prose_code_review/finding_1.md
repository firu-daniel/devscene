### 1. Cut the second "never skip on an absent index" rule from Phase QA

**File:** `plugin/instructions/user_review_fixes_instructions_core.md` → `## Phase QA — UI-test augment + QA loop` — "Never skip because `<ui_test_index>` is absent: QA.0's writer decides."
**Class:** Broken contract
**Failure:** If the orchestrator loads `user_review_fixes_instructions_core.md`, then it reads "Never skip because `<ui_test_index>` is absent: QA.0's writer decides.", which changes nothing it does.

This branch replaced three paragraphs with one, and the new paragraph ends on a rule the paragraph directly above it already states. The gate paragraph says to skip when "QA.0's writer returns an `outcome` of `no_ui` — never because `<ui_test_index>` is absent". That covers both halves of the new sentence: an absent index is no skip, and the writer's return decides. `.claude/context/plugin.md` → `## Writing agent prose` says each rule is stated once.

**Fix:** replace the paragraph

```markdown
After Phase A, augment the UI-test plan (QA.0), then run the orchestration core's Phase E over it (QA.1+). Never skip because `<ui_test_index>` is absent: QA.0's writer decides.
```

with

```markdown
After Phase A, augment the UI-test plan (QA.0), then run the orchestration core's Phase E over it (QA.1+).
```

- [ ] Leave the gate paragraph above it unchanged: it is the one that keeps the rule.
- [ ] Leave the `<ui_test_index>` row of `## Setup` step 2 unchanged: there it tells the reader that an absent file is not a missing-file stop.

**Verification:** `grep -n 'Never skip because' plugin/instructions/user_review_fixes_instructions_core.md` prints nothing, and the gate paragraph still holds "never because `<ui_test_index>` is absent".
