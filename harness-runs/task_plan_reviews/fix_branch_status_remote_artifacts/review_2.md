# Task plan review — round 2

verdict: FAIL
review_mode: converging

Round 1's Must Fix 1 (the gate narrowed with a ledger present) and Must Fix 2 (the inline fetch command) are both resolved in `task_1_plan.md` and `task_3_plan.md`. The revised gate text raises the new finding below.

## Must Fix
1. **The rewritten step-5 gate makes the absent-ref "artifacts are unavailable" arm unreachable for every run read from the branch (`task_1_plan.md`)**
   The step-3 ref-probe bullet promises that on a non-zero exit *"step 5 reports its artifacts as unavailable, the same way it reports a removed `worktree`"*. Step 5's **Fallback** bullet repeats that promise for *"an absent remote-tracking ref"*. The rewritten **Gate** has three disjuncts:
   - the ledger read from step 3's source;
   - review artifacts in step 3's source;
   - a local record's `status`.

   It also says a Remote record's last-synced `status` *"never decides it"*. When the ref is absent, every read from that source prints nothing, so the first two disjuncts are false. The third applies only to local records. So a Remote record, or a run with no local record, whose ref is absent **never passes the gate**. It always gets today's skip line, *"no review artifacts yet — run still in <phase>"*, and the Fallback's absent-ref arm can never fire.

   This hits the common end state of a remote run: it completes, its branch is merged and deleted, and a pruning fetch removes `refs/remotes/origin/<branch>`. Today's gate admits that record on its `completed` status. The revised text's own claim, *"Every run today's gate admits is still admitted"*, is therefore false for Remote records. That also leaves round 1's Must Hold unmet ("Step 5's gate admits every run today's gate admits"). The two dry examples in **Verification** both have an available source, so neither catches it.
   **Raised against:** "for a local record, `status` is `completed`/`failed`. … A Remote record's last-synced `status` never decides it, and is never the reason step 5 is skipped."
   **Must hold:** For a focused run whose step-3 artifact source is unavailable (an absent remote-tracking ref or a removed `worktree`), the text leads to exactly one stated outcome, the one-line artifacts-unavailable note. It never leads to the "no review artifacts yet — run still in <phase>" skip line. The step-3 probe bullet, the step-5 Gate and the step-5 Fallback agree on that outcome.
   **Class:** Wrong behaviour
   **Failure:** Take a Remote record with last-synced `status` `completed` whose branch was deleted after merge, so `git log -1 … refs/remotes/origin/<branch> --` exits non-zero. If the implementer writes step 5 as Task 1's Gate bullet states, then `/devscene:branch-status <branch>` prints "no review artifacts yet — run still in <phase>" for a finished run, instead of the "artifacts are unavailable" note that step 3's probe bullet and step 5's Fallback specify.
   **Fix:** In `task_1_plan.md`, Step 5, make the Fallback decide before the Gate. When step 3's artifact source is unavailable (the ref probe exited non-zero, or the local `worktree` is gone), step 5 prints only the one-line artifacts-unavailable note, and the gate is not evaluated. The gate runs only on an available source. Reword the Gate's closing sentence so its "every run today's gate admits" claim covers available sources only, or drop that claim. Add a third dry example to **Verification**: a Remote record with synced `status` `completed` and an absent ref. It prints `Branch on GitHub: not available here …` and the artifacts-unavailable note, and never the skip line. In `task_3_plan.md`, extend the restated "reached review" bullet to say that a run whose source is unavailable gets the not-available note in place of the skip.

## Should Fix
1. **Round 1's Should Fix 1 on `task_2_plan.md` ("Three consumers" → "Four consumers") is still unaddressed.** It is outside this round's changed text and is noted only for the record.
