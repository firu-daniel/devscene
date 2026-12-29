### Task 23 — Take a round's tests out of the shared modules

**Goal:** The modules several flows read no longer tell a round's session to run the interactive tests or to flip `R4`.

**Depends on:** Task 22: the fixes fork flips no ledger entry, notes only what it meets in the fixes, and writes the dispatch-additions record after each failed test round's last fix.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/improvement_observations_instructions.md`
- `plugin/instructions/dispatch_discipline_instructions.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md`: in §1.5 every entry of a user-review round is the flow host's, `R0` to `R5`, `R4` included. In §1.7 a round's session takes none of those steps: it resumes at the list the flow host hands it and at nothing else. §1.6 keeps the rules for a commit call, which that session's calls still cite; its example subject may name any entry. The two templates and §1.3 do not change.
- [ ] `improvement_observations_instructions.md`: the title and the opening name the session's part, the fixes of a failed round of interactive tests. The trip-wires stay, since the fork names which of them it uses; drop the shape of round-suffixed folders under **Counting rounds.** only if no trip-wire the fork names still counts them.
- [ ] `dispatch_discipline_instructions.md` → `## Write point — once per phase, never per dispatch`: one line, that the fixes of a user-review round typed in a terminal write once per failed test round, after its last fix and before the session issues the flow host's command, each time adding to the same record.
- [ ] `task_plan_writing_instructions_autonomous.md` → the clarification channel: the flow host writes the question files of a user-review round's interactive tests too. What it does not write are the questions the session raises in the fixes, which have no file. Under **Any other origin, user-review-fix flow**, the pairs of the interactive tests join the list the flow host reads and a session reads none of. The whole clause on a Phase `QA` pair goes, its pointer to the fixes fork's **On resume** paragraph, which Task 22 removed, included.

**Verification:**

- `grep -rn "On resume" plugin` finds no citation of the fixes fork, and `task_plan_writing_instructions_autonomous.md` names no pair a session reads.
- `grep -rnE "R4" plugin/instructions/autonomous_pause_and_ledger.md` shows the template, the rules on `[-]` and no flip by a session.
- `### 1.3 Templates` is byte-identical, since the flow host's ledger templates are held to it.

**Deviations from plan:**

- §1.2 of `autonomous_pause_and_ledger.md` also lost its line on a session's flip being a commit of its own: the plan names §1.5 to §1.7 alone, but no session flips an entry any more.
