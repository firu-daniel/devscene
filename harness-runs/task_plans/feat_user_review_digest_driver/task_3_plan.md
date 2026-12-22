### Task 3 — Cover a round in the digest module's script-driven path

**Goal:** Make the clarification-digest module tell an engine session what to do on a user-review round whose digest step the run driver ran, as it already does for a task run.

**Background for the implementer, not text for the file.** The driver writes a round's blocks in the same format as a task run's, and resolves the round's ledger entry `R5c`. The round's own D.2 counting rule is written by Task 4 into `plugin/instructions/user_review_fixes_instructions_autonomous.md` → Override J, **D.2 Done summary.**

**How the file is written.** Its reader is the engine session that runs or skips the step. Every sentence is a direct instruction or a fact that session acts on; state no driver behaviour it does not act on. Keep every heading of the file byte-identical, because other files cite them.

### Targets

- `plugin/instructions/clarification_digest_instructions.md`

**Work:**

- [ ] **`## The script-driven path — what the run driver writes`, its first two paragraphs.** The first says that on a task run or a user-review-fix round the run driver started, the driver can run this step itself and resolve its ledger entry. The second names the entries: `Dc` in the task flow, `R5c` in the user-review-fix flow. The two bullets (**The entry resolved**, **The entry open**) and the **A driver block** paragraph stay as they are.
- [ ] **`## Surfacing it in the Done summary`.** Keep the bullet's literal and the rule for a session that wrote blocks. Add one sentence: a session that skipped the step because the entry was resolved follows its fork's Override for the bullet.

**Verification:**

- `git grep -n "R5c" -- plugin/instructions/clarification_digest_instructions.md` shows the entry named beside `Dc`.
- `git diff` on the file changes no line opening `#`.
- The tree guards whose `covers` in `devscene.config.json` → `treeGuards` match the file pass, each through `npm test --workspace cli -- <its test value>`.
