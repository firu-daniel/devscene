### 2. Override G's resume rule restates, for `R5o`, the case the clause before it already settles

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md` (`## Override G — pause/resume + flow-progress ledger (fixing half)` → **Resume-from-ledger.**) — "A session entering at `R5o` runs no docs phase and dispatches no `statistics-plan-writer`."
**Class:** Broken contract
**Failure:** If the fixes fork's engine session loads `plugin/instructions/user_review_fixes_instructions_autonomous.md`, then it reads "A session entering at `R5o` runs no docs phase and dispatches no `statistics-plan-writer`.", which changes nothing it does.

The sentence just before it already says "within Phase D, start at its first open closing entry and run no resolved step again". A session that enters at `R5o` has `R5d` and `R5s` resolved, so that clause already stops it from running the docs phase and from dispatching `statistics-plan-writer`. Canonical-doc §1.7 step 3 says the same, and the session already reads it. The added sentence walks through one case of a rule that is stated once already. That is a **Prose volume** addition to an instruction file, and it breaks the lessons-ledger rule *"State a new behaviour once, in the section that decides it, and cite it from everywhere else; never re-walk in prose the cases that other arms or sections already route"* (`harness-runs/lessons.md` → `## Agent prose`).

The precedent this fork mirrors does without it. The task engine's fork, `plugin/instructions/plan_orchestration_instructions_autonomous.md` → **Resume-from-ledger.**, has no such sentence.

**Fix:** delete that one sentence, and keep the rest of the **Resume-from-ledger.** paragraph as it is. No instruction replaces it. The paragraph then ends:

```
… at `RU`, run QA.0 from its start; within Phase D, start at its first open closing entry and run no resolved step again.
```

This fix edits no test file, so it runs no test. The tree guards its change selects, per `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, still apply.
