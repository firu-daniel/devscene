### 2. `## Override I` gains two reasons its session does not act on

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override I — improvement observations intake (autonomous fork only)`) — "an earlier round's findings carry the same tokens" and "which every round of the branch shares"
**Class:** Broken contract
**Failure:** If the round's session loads `user_review_fixes_instructions_autonomous.md`, then it reads "an earlier round's findings carry the same tokens" and "which every round of the branch shares", which change nothing it does.

This branch adds both clauses. Each gives the reason for an instruction beside it that is already complete: take only commits after `<ledger_hash>`, and count only the files the given `git log` command prints. `.claude/context/plugin.md` → `## Writing agent prose` says to drop rationale the agent does not act on.

**Fix:** two edits in that file.

1. In the bullet **Nothing from before the hand-off.**, replace

   ```markdown
   For the last two, take only commits after `<ledger_hash>`, which step 1 of **D.2 Done summary.** below finds: an earlier round's findings carry the same tokens.
   ```

   with

   ```markdown
   For the last two, take only commits after `<ledger_hash>`, which step 1 of **D.2 Done summary.** below finds.
   ```

2. In the bullet **Per-unit layer-reviewer rounds of the fixes**, replace

   ```markdown
   `<per_item_findings_root>` (`item_<K>/review_<i>.md`), which every round of the branch shares. Count only
   ```

   with

   ```markdown
   `<per_item_findings_root>` (`item_<K>/review_<i>.md`). Count only
   ```
