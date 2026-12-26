# Review plan meta-review — iteration 0

## Should Fix
1. **Finding 1's fix removes the text another sentence of the same module points to** — refers to review finding #1. File: `harness-runs/code_reviews/feat_terminal_task_closing_steps_on_graphs_code_review/finding_1.md`.
   Step 2 replaces the paragraph of `plugin/instructions/improvement_observations_instructions.md` → `## The script-driven path — what the run driver writes` that says when the driver creates, extends and commits the intake file. The **One write per round** bullet in `## Where it runs & the non-blocking rule` still says "when the run driver writes is `## The script-driven path — what the run driver writes`". After the fix, that section no longer states it. The finding's closing "Change nothing else in either section" does not mention the bullet. The heading still resolves and no step of the session depends on the lost statement, so this is not a Must Fix. Confirmed by reading alone: the module and the finding's replacement text.
   **Fix:** in `finding_1.md`, add a step that cuts the bullet to "**One write per round**, at that single point.", dropping its second sentence.
