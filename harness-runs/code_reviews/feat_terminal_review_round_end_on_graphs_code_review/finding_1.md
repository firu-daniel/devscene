### 1. Two documents still cite the deleted digest instruction module

**File:** `docs/cli.md` — "a revert is made with the file tool, because `git restore` and `git checkout` sit in the profile's `ask` list"; and `docs/converging-plan-reviews.md` (`### Cap hits`) — "Only the two autonomous flows write the committed digest"
**Class:** Broken contract
**Failure:** If a maintainer opens `plugin/instructions/clarification_digest_instructions.md`, which both sentences cite as their source, then the file does not exist.

This branch deletes `plugin/instructions/clarification_digest_instructions.md`. Two live citations of it are left outside the dated entries of `docs/flow-graph-walker.md`, whose new section already says what it supersedes:

- `docs/cli.md`, the paragraph that opens *"A remote job passes the base profile, checked"*, cites it in parentheses beside `plugin/instructions/dispatch_discipline_instructions.md` for the rule that a revert is made with the file tool. That rule still stands in `dispatch_discipline_instructions.md` → `## Commit mechanics`, so the second citation is simply dropped.
- `docs/converging-plan-reviews.md` → `### Cap hits` cites it for who writes the committed digest. The section is a method for a measurement still to be made, not a dated record. The flow host writes the digest now.

The task prompt asks that nothing in the repository still describes an instruction only the session's way of doing these steps used.

**Fix:**

1. In `docs/cli.md`, replace

   ```
   (`plugin/instructions/dispatch_discipline_instructions.md`, `plugin/instructions/clarification_digest_instructions.md`)
   ```

   with

   ```
   (`plugin/instructions/dispatch_discipline_instructions.md`)
   ```

2. In `docs/converging-plan-reviews.md`, replace

   ```
   Only the two autonomous flows write the committed digest (`plugin/instructions/clarification_digest_instructions.md`)
   ```

   with

   ```
   Only the two autonomous flows write the committed digest (`devscene-flow-host/src/devscene_flow_host/host/clarification_digest_step.py`)
   ```

Change nothing in `docs/flow-graph-walker.md`: its older entries keep their text.

**Verification:** `git grep -n clarification_digest_instructions -- docs/cli.md docs/converging-plan-reviews.md` prints nothing.
