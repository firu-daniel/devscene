### 3. The `R5d` flip's "its skip included" reads as the `phases.docs` gate, where §1.5 forbids an `[x]`

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override G — pause/resume + flow-progress ledger (fixing half)` → **Phase D's five closing entries, in this order.**, the `R5d` bullet) — "whichever way it ended, its skip included"

**Problem.** The bullet tells the session to flip `R5d` "alone, when **Override H**'s docs phase ends, whichever way it ended, its skip included". In Override H, the docs phase's one named skip is its gate: **"Skip this phase unless `phases.docs` is `true` in `devscene.config.json`."** Read that way, the bullet has the session write `[x]` over `R5d` when the docs phase never ran because `phases.docs` is `false`.

That contradicts `plugin/instructions/autonomous_pause_and_ledger.md` → §1.5: **"Never write `[x]` over an entry whose phase never ran — not for a `phases.*` flag that is `false`"**. An `R5d` the flag turns off is seeded `[-]`, never flipped.

The case is reachable. A ledger seeded `R5d` `[ ]` with `phases.docs` `true` meets a live `phases.docs` `false` after a mid-branch edit, the case §1.4's **Tie-break** describes. The bullet then commits `chore: Flow progress R5d for <branch>` over a docs phase that did not run. §1.8's `phases:` check still halts the round before its Done summary, so this is a Should Fix and not a Must Fix. The only observable result is a wrong `R5d` mark on the branch, which the §1.8 remedy then has to account for.

The skip the bullet means is the docs phase's own **Nothing to survey.** end (`plugin/instructions/docs_phase_instructions.md`, which logs `docs phase: no product-code changes — skipped`). The task fork's precedent names that end explicitly and leaves the gate out: `plugin/instructions/plan_orchestration_instructions_autonomous.md` → Override G, "`Dd` — when **Override H**'s docs phase ends, whichever way it ended, the end where nothing needed a survey included." The round's bullet dropped that wording for one that is ambiguous.

**Fix:** in `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override G — pause/resume + flow-progress ledger (fixing half)`, in the `R5d` bullet under **Phase D's five closing entries, in this order.**, replace `its skip included` with `the end where nothing needed a survey included`. The bullet then reads:

```
  - `R5d` — alone, when **Override H**'s docs phase ends, whichever way it ended, the end where nothing needed a survey included. Never flip an `R5d` seeded `[-]`.
```

Change nothing else. This fix edits no test file, so it runs no test. The tree guards its change selects, per `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, still apply.
