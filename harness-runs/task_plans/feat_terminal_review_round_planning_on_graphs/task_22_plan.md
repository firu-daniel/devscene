### Task 22 — Take a round's start and planning out of the ledger and pause module

**Goal:** `autonomous_pause_and_ledger.md` gives the session of a user-review round only what it still does: read the ledger, resume from it, flip `R3` to `R5`, check completion, and pause during the fixes.

**What is true.** The flow host creates or replaces the round's ledger, runs the screen, writes `R0`, flips `R1` and `R2`, commits each planning round and pauses during planning. When the session first reads the ledger it is the active round's, with `R0` to `R2` resolved.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`

**Work:**

- [ ] §1.4: the ledger exists when a session of either engine first reads it, and no session creates, recreates or resets one. The round comparison, the create and re-seed writes and **The screen entry.** go. **Tie-break.** stays: §1.8 cites it.
- [ ] §1.5: the flip table loses the fix-plan fork's row, and the sentences on who writes `R0`, `R1` and `R2` say the flow host does on both routes. What the run driver flips on a headless round stays. §1.6 loses its creation call only where no session issues one; its flip forms and exits stay word for word, because tests pin them.
- [ ] §1.7: step 4's `R1` bullet and step 5's clause on the fix-plan phase's pairs go. Add for the round what the section says for a task run: when the first `[ ]` entry is before `R3`, the session runs nothing and returns to its calling command, whose steps start the flow host.
- [ ] §2.2, §2.3 and §2.5: **Planning artifacts only**, **A round's set.** and the fix-plan bullets go. The pause steps the fixes and the interactive tests use stay.
- [ ] §1.3's two fenced templates and §1.8 stay as they are: the flow host's ledger templates are copied from the first.

**Verification:**

- `git grep -nE "fix-plan fork|Override 2|re-seed" -- plugin/instructions/autonomous_pause_and_ledger.md` shows no step of a session. The templates' own line on a round stays.
- `git diff` shows no change inside the fenced templates or §1.8.
- `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/instructions/user_review_fixes_instructions_autonomous.md` cite only sections that still exist.

**Deviations from plan:**

- §1.3's prose outside the two templates also changed, and one phrase each in §1.6 (the landed-commit rule) and §3: they told a session how to write a new ledger, its `[-]` markers, its `## Run mode` lines and its screening record, or named its creation, which no session does any more.
- `claude plugin validate --strict plugin` was refused by the permission layer and did not run. That the manifest still validates rests on reading: this task changes one instruction file and no manifest or frontmatter.
- `user_review_fix_plan_writing_instructions_autonomous.md` still cites the removed **The screen entry.**, **Planning artifacts only**, **A round's set.** and the creation call until Task 25 removes those sections.
