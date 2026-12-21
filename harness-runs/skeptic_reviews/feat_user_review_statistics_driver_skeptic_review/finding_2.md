### 2. The start command re-walks Phase D's resume cases, which Override G and §1.7 already route

**File:** `plugin/commands/branch-start-user-review-fix-autonomous.md` (`## Steps` → **A round the run driver started — after step 3.**) — "Phase D starts at its first open closing entry: where `R5d` is resolved, run no docs phase; where `R5s` is `[x]`, also dispatch no `statistics-plan-writer`."
**Class:** Broken contract
**Failure:** If the fixes engine session loads `plugin/commands/branch-start-user-review-fix-autonomous.md` on a round the run driver started, then it reads "Phase D starts at its first open closing entry: where `R5d` is resolved, run no docs phase; where `R5s` is `[x]`, also dispatch no `statistics-plan-writer`.", which changes nothing it does.

Task 7 added this sentence. The session that reads it goes on to step 7, which loads `plugin/instructions/user_review_fixes_instructions_autonomous.md`. Four rules there, and in the documents it cites, already settle every case the sentence lists:
- Override G → **Resume-from-ledger.**: "within Phase D, start at its first open closing entry and run no resolved step again".
- Override H → **Ledger / resume (Override G).**: "after the flip it never runs again".
- Override D → **Trigger / ordering.**: "Where `R5s` is already resolved, skip D.1, this commit and the flip."
- The core's `## Phase D — Done`: "Where this flow keeps a ledger and `R5s` is already resolved, skip D.1."

Canonical-doc §1.7 step 3 states the rule a fifth time. Without the sentence, a session entering at `R5o` still runs no docs phase and dispatches no `statistics-plan-writer`.

Code-review Finding 2 removed the same restatement, "A session entering at `R5o` runs no docs phase and dispatches no `statistics-plan-writer`.", from Override G on exactly these grounds. That review did not raise this second copy in the command. It is a **Prose volume** addition to a command file, the class this review's `### Must Fix triggers` grades Must Fix. It also breaks *"never re-walk in prose the cases that other arms or sections already route"* (`harness-runs/lessons.md` → `## Agent prose`).

The paragraph's existing `R3`, `RU` and `RG` clauses are out of this finding's scope. This branch did not add them.

**Fix:** in `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Steps` → **A round the run driver started — after step 3.**, delete the sentence ` Phase D starts at its first open closing entry: where `R5d` is resolved, run no docs phase; where `R5s` is `[x]`, also dispatch no `statistics-plan-writer`.`, with its leading space, and change nothing else. The paragraph then reads, from its `RG` clause on:

```
… where `RG` is `[x]`, also run no Phase G and dispatch no `test-fix-plan-writer`; where `RG` is `[ ]`, run Phase G from its G.0. Without that text, run every step.
```

No instruction replaces the sentence. This fix edits no test file, so it runs no test. The tree guards its change selects, per `plugin/instructions/unit_loop_core.md` → `## The test-run rule`, still apply.
