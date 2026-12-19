### 1. Both autonomous forks restate the docs phase's resume rule

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`## Override H`) — "and it continues from its target list"; `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override H`) — "and it continues from this round's section of the target list"
**Class:** Broken contract
**Failure:** If the autonomous orchestrator loads either fork, then it reads "and it continues from its target list" or "and it continues from this round's section of the target list", which changes nothing it does.

Both `## Override H` sections already tell the orchestrator to read `docs_phase_instructions.md` and follow it, and to enter the phase again on a resume. What happens on entry is decided by that file's `### Entering the phase`, which the orchestrator runs on every entry. The added clauses state the same behaviour a second time. `harness-runs/lessons.md` → `## Agent prose` forbids this: "State a new behaviour once, in the section that decides it, and cite it from everywhere else".

**Fix:** remove the two clauses and keep the rest of each bullet.

In `plugin/instructions/plan_orchestration_instructions_autonomous.md`:

```markdown
- **Ledger / resume (Override G).** The docs phase owns `Dd`. A pause before the flip re-enters it; after the flip it is never run again, a failed run of it included.
```

In `plugin/instructions/user_review_fixes_instructions_autonomous.md`:

```markdown
- **Ledger / resume (Override G).** The docs phase has **no** ledger entry: a resume before the `R5` flip enters it again.
```
