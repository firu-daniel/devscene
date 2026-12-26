### Task 20 — Bring the other shipped texts in line

**Goal:** The shipped script comments and state-directory READMEs say who starts and plans a user-review round typed in a terminal.

**What is true.** In such a round the flow host writes or replaces the ledger, runs the screen, checks the tree, has the fix plan written and reviewed, writes `fix_plan_<N>_answers.md`, commits all of it and ticks `R0`, `R1` and `R2`. From `R3` on the round's session does everything from its instructions and ticks the entries, the observations and the clarification digest included. What the flow host noticed during the planning is put into the observations file at the session's own step, by one call.

**Depends on:** Task 18 for the script's verbs.

### Targets

- `cli/templates/scripts/prompt-injection-screen.sh`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/improvement_observations/README.md`
- `cli/templates/state-dir/plan_revisions/README.md`

**Work:**

- [ ] `prompt-injection-screen.sh`, header, **READERS OF THESE STRINGS**: the readers of the `Raised by:` line are the flow host's modules and the digest's instructions. The fix-plan file's Override 2(a) and the hand-written halt go: no session writes or reads that line in planning any more. The code does not change.
- [ ] `flow_progress/README.md`: who creates or replaces a round's ledger and flips which entry, for a round typed in a terminal. The headless part stays.
- [ ] `improvement_observations/README.md`: a typed round's file holds `# Run driver — ` sections for its planning, written at the session's own step, beside the session's block under the round's label. Say that nothing is in the file before that step.
- [ ] `plan_revisions/README.md`: the answers file is written by the flow host on both routes.

**Verification:**

- `git diff` shows only comment lines changed in the script.
- Each changed sentence still covers a headless round, a task run and a docs catalog run as before.

**Deviations from plan:**

- `prompt-injection-screen.sh`, header, **WHO RUNS IT** also changed: it said the session of a typed user-review round runs the script, which the flow host now does.
- Two files outside the targets, `cli/templates/scripts/README.md` and a comment in `cli/src/generators/outerLoopScripts.ts`, said the session runs the screen. Both now name the flow host; no later task owns them.
- `improvement_observations/README.md`: the sentence on an absent file after a run without the driver now also allows for a step not reached and a step that failed. It said absence never meant a failed step, which the paragraph's own best-effort rule contradicts.
- **Assumption:** the header names the flow host's readers as the modules that import `SCREEN_ORIGIN`, not one by one, so a new reader needs no edit there. Reversible: comment text only.
