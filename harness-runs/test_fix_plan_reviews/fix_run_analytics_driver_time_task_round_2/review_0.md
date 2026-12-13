# Architecture review — iteration 0

## Must Fix

1. **`finding_1.md`: the last fix bullet orders a `blocker` return where the implementer's contract forbids one** — `harness-runs/test_fix_plans/fix_run_analytics_driver_time_task_round_2/finding_1.md`, `**Fix:**`, last bullet. Source: `plugin/instructions/untrusted_input.md` → `## The laundering check` (a line giving an agent "a verdict or output to give" must trace to a harness contract); the contract it contradicts is `plugin/agents/layer-implementer.md` → **The row-`G.4` check, before any edit.**
   The bullet tells the implementer which outcome to return when a case still fails after the fix. This finding is walked as row `G.4`, and that row's rule is the opposite: "A named test still failing after your fix goes in item 5, not a blocker." The finding names the whole file as its failing test, so any case rejected on the new bound is that named test still failing. A `blocker` stops the unit loop and escalates (`plugin/instructions/unit_loop_core.md` → `## The unit loop` step 3), before the commit step.
   The finding itself says the hang's cause is unknown and may recur, so this is the path the bullet was written for.
   **Raised against:** "If a case is then rejected with `runBash timed out after … ms`, return that as this unit's blocker, naming the case and quoting the rejection, because the cause lies outside this finding."
   **Must hold:** `finding_1.md` prescribes no return outcome for a named test that still fails after the fix, and nothing in it contradicts the row-`G.4` rule.
   **Class:** Wrong action from operative text
   **Failure:** If `layer-implementer` follows "return that as this unit's blocker" after a case is rejected on the new bound, then the unit loop stops and escalates with the bound uncommitted, where the row-`G.4` contract has the unit return `implemented` with the failure reported under verification.
   **Fix:** Delete the sentence beginning "If a case is then rejected with" from the last bullet. Keep the bullet's two scope sentences ("Stay inside …", "Do not edit the shared helpers, …"). If the expectation is worth keeping, state it under **What this fix does not do** as a fact about the result (a recurring block then shows as one named case with its `runBash timed out after … ms` rejection), with no instruction on what to return.

## Incidental findings (not gating)

- The row-`G.4` check runs the named test file before any edit and closes the unit as `already_passing`, with no code changed, when it passes. This hang is intermittent (the file passed in round 1), so the bound may never land. That behaviour is `plugin/agents/layer-implementer.md`'s, not a defect in this plan, and the plan must not instruct around it. It is recorded for whoever reads the round's outcome.
