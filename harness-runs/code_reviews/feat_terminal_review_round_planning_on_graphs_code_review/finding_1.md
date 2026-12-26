### 1. The fixes fork restates two rules that the files it sends its reader to already own

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- site A: `## Override G`'s paragraph **Resume-from-ledger.** — "When the ledger's first `[ ]` entry is before `R3`, run nothing and return to the calling command."
- site B: `## Override I — improvement observations intake (autonomous fork only)` — "**Skip the rest of the step when this session observed nothing and the intake file is not on disk**"

**Class:** Broken contract
**Failure:** If the session of a typed user-review round loads `plugin/instructions/user_review_fixes_instructions_autonomous.md`, then it reads "When the ledger's first `[ ]` entry is before `R3`, run nothing and return to the calling command", which changes nothing it does, because the same line has it apply `autonomous_pause_and_ledger.md` §1.7, and that section gives the same order.

This branch added each rule in two places that the same session reads:

- **Site A.** `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.7 Resume-from-ledger (every fork, on every (re-)entry)` gained the paragraph **A user-review round's session resumes at `R3` or later.** ("When the first `[ ]` entry is before `R3`, it runs nothing and returns to its calling command"). The fork's line opens "On (re-)entry apply canonical-doc §1.7" and then repeats that paragraph. The next sentence, "Otherwise go to the first `[ ]` `## Fixing` entry, and skip every `[x]` and every `[-]` phase", repeats §1.7's items 2 and 3.
- **Site B.** `plugin/instructions/improvement_observations_instructions.md` → `## Where it runs & the non-blocking rule` was changed to say when the step is skipped: "when this session observed nothing and the branch's intake file is not on disk, tested after the `observations` call where your fork's Override makes one", and to enter it "when the branch's intake file is on disk, tracked or not". The fork's bullet says the same, and the fork sends the session to that module two lines earlier.

The rule broken is in `harness-runs/lessons.md` → `## Agent prose`: "State a new behaviour once, in the section that decides it, and cite it from everywhere else". `.claude/context/plugin.md` → `## Writing agent prose` states it too ("Each rule is stated once").

Step 6 of `plugin/commands/branch-start-user-review-fix-autonomous.md` is not a third copy: it says what the command does after the return. Leave it as it is.

**Fix:** edit `plugin/instructions/user_review_fixes_instructions_autonomous.md` only.

1. Site A. Replace this text:

   ```
   **Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7. When the ledger's first `[ ]` entry is before `R3`, run nothing and return to the calling command. Otherwise go to the first `[ ]` `## Fixing` entry, and skip every `[x]` and every `[-]` phase. Within Phase A and the QA run,
   ```

   with:

   ```
   **Resume-from-ledger.** On (re-)entry apply canonical-doc §1.7. Within Phase A and the QA run,
   ```

   Keep the rest of the paragraph as it is.

2. Site B. Delete this whole bullet:

   ```
   - **Skip the rest of the step when this session observed nothing and the intake file is not on disk**, flipping `R5o` alone. With the file on disk, tracked or not, still enter it.
   ```

   The module's two bullets own the rule, its flip of the step's entry included.
