# Task plan review — round 3

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_1_plan.md`, Step 5 Gate: the claim "On an available source, every run today's gate admits is still admitted" is still not exact.** Take a Remote record whose synced `status` is `failed` and whose branch is still on origin, but which failed before review: no review artifacts on the branch, and ledger `Bg` at `[ ]`. Today's gate admits it on `status`. The revised gate does not, because a Remote record's `status` "never decides the gate", so the run gets the skip line. The task prompt intends that behaviour, since a remote status is stale, and the resulting output is defensible. Only the sentence's universal claim is wrong. Qualify it to local records, or drop it.
2. **`task_1_plan.md`, step-3 probe bullet versus step 4.** The bullet says *"Every later read from this source then prints nothing"*. Step 4's ledger bullet says an absent ledger prints `Phase (ledger): no ledger on <source>`. When the ref is absent, the plan does not say which of the two step 4 follows. The text is unchanged from earlier rounds, and the probe's own `not available` line already gives the case a stated outcome, so no step fails. State which rule wins.
3. **Round 1's Should Fix 1 on `task_2_plan.md` ("Three consumers" → "Four consumers") is still unaddressed.** It is outside this round's changed text and is noted only for the record.

Round 2's Must Fix 1 is resolved:
- In `task_1_plan.md`, step 5 now decides an unavailable source before the gate, and gives it one outcome, the artifacts-unavailable note.
- The step-3 probe bullet cites that outcome.
- The old trailing Fallback bullet is folded into that check and not stated twice.
- A third dry example covers a deleted-after-merge Remote record whose status is `completed`.
- The bullet `task_3_plan.md` restates agrees with all of this.

Both Scope register derivation entries were re-run verbatim. They reach 33 and 1 files, and all 34 are rows of the register.
