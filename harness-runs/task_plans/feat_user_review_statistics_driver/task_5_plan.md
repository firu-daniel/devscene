### Task 5 — Make the user-review core's Phase D readable by the driver, and its statistics bullet three-armed

**Goal:** Let the run driver cut D.1's prompt from the user-review core, let a session skip D.1 once the round's statistics entry is resolved, and let the Done summary report statistics this session did not write, or say why none were written.

**Depends on:** Task 4, which defines the round's closing entries in `plugin/instructions/autonomous_pause_and_ledger.md`: `R5d` docs, `R5s` statistics, `R5o` observations, `R5c` digest, then `R5`, the completion check, its flip and the Done summary. A closing entry is `[x]` once its step wrote its artifact, had nothing to write, or failed and logged why.

**Where this task stops.** This core is shared with the semi-autonomous fork, which keeps no ledger and always runs D.1 in the same session, so no rule here may need a ledger unconditionally. The autonomous fork's rule for a session that did not run D.1, and every flip, are Task 6's. The run driver cuts its prompt from the fenced blocks under the D.1 heading, and needs exactly one: Task 1's graph names `instructions/user_review_fixes_instructions_core.md → ## Phase D — Done → ### D.1 Update the branch-statistics file (post-user-review)`.

### Targets

- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] **The skip.** After `## Phase D — Done`'s opening sentence, add the line the orchestration core's Phase D carries: where this flow keeps a ledger and `R5s` is already resolved, skip D.1.
- [ ] **D.1's one fenced block.** Turn the heartbeat's fenced block into inline code in the preceding sentence, as `plugin/instructions/plan_orchestration_instructions_core.md` → `### D.1` does: `[D · statistics] → statistics-plan-writer  (#<total_dispatches>)`. Keep the heading and the prompt block byte for byte.
- [ ] **D.1's `not_written` arm.** Report the cause or the failed check in your own output and keep it for the third arm of D.2's **Branch statistics** bullet. The flow still continues into D.2, and the arm still never reaches `<escalate>`. Remove *"skip the statistics summary bullet"* and *"without that bullet"*.
- [ ] **D.2.**
  - Extend the opening provenance rule so a figure may also be read from a committed artifact its bullet names, as the orchestration core's D.2 does.
  - The **Branch statistics** bullet takes the first of three arms that applies:
    1. this session ran D.1 and it returned `written`: the `success_rate` and path from that return;
    2. this session did not run D.1: the driving fork's rule for it, where the fork states one;
    3. neither: say "no branch statistics were written for this round", with the cause where this session holds it, and otherwise say that the cause is unreachable to this session.
- [ ] **The stop condition.** In **Phase-D completion check fails.**, *"the check that runs before the terminal statistics entry is flipped"* becomes the check that runs before the round's terminal entry is flipped. Keep the rest of the condition.

**Verification:**

- Between the D.1 heading and the D.2 heading the file holds exactly one fenced block, the prompt.
- `grep -n -e "omit this bullet if D.1" -e "terminal statistics entry" -e "without that bullet" plugin/instructions/user_review_fixes_instructions_core.md` prints nothing.
- Read as the semi-autonomous fork, which runs D.1 in the same session and keeps no ledger: the skip never applies, and D.2's first or third arm does.
