### 4. Apply this branch's cuts to the supervised fix command, which still carries a copy

**File:** `plugin/commands/branch-implement-user-review.md` → `## Steps`, step 3 — "this index carries the `## Phase 2 Readiness — Ordered Fix List` + a `### K. Title` pointer per finding" — and step 4 — "Where it references `<branch>_fix_plan*.md`, substitute"
**Class:** Broken contract
**Failure:** If the supervised orchestrator loads `branch-implement-user-review.md`, then it reads "this index carries the `## Phase 2 Readiness — Ordered Fix List` + a `### K. Title` pointer per finding + the `## Source observations` section", which changes nothing it does.

Two parts of this command no longer match what the branch did.

1. **A missed copy.** The branch cut the list of what the fix-plan index contains from `user_review_fixes_instructions.md`, `user_review_fixes_instructions_core.md`, `unit_loop_core.md` and the sibling command `branch-implement-user-review-semi-autonomous.md`. Step 3 here carries the same list and was left. The task prompt asks for the same change in every file that carries a copy, and `harness-runs/lessons.md` → `## Agent prose` holds the same rule. The story's derivation command D2 missed this file because it searched for `per-finding pointers + `, while this copy says "pointer per finding".
2. **An instruction with nothing left to act on.** Step 4 tells the reader to substitute the active index wherever `user_review_fixes_instructions.md` writes `<branch>_fix_plan*.md`. This branch removed every use of that pattern from the file. Phase 1 there now reads the index "at the path the calling command passed in", so this step should simply pass it.

**Fix:**

- [ ] In step 3, replace

  ```markdown
  The fix plan is **split**: this index carries the `## Phase 2 Readiness — Ordered Fix List` + a `### K. Title` pointer per finding + the `## Source observations` section, and the per-finding detail files live in the mirrored folder
  ```

  with

  ```markdown
  The per-finding detail files live in the mirrored folder
  ```

  and leave the rest of the step, from `` `<branch>_fix_plan/` (round 1) `` on, as it is.
- [ ] Replace the whole of step 4 with

  ```markdown
  4. Read `${CLAUDE_PLUGIN_ROOT}/instructions/user_review_fixes_instructions.md` and follow it, with the index from step 3 as the active fix-plan index.
  ```

**Verification:** `grep -nF -e 'pointer per finding' -e '_fix_plan*.md' plugin/commands/branch-implement-user-review.md` prints nothing. Step 3 still says how to pick the latest round and where `finding_<K>.md` lives.
