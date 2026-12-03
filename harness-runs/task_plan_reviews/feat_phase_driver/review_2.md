# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_8_plan.md` — a lost walk parked at a writer's own question still resets the cap.** Task 8 treats every start that delivers writer pairs as a deliberate start, so the counter begins at 0 (*"A start that delivers writer pairs (`pairs` non-empty) … its counter begins at 0"*). That rule also covers a walk that is lost while a `task-plan-writer.questions` park is answered. For example, the walk is discarded by Task 7's `continue` on the same drive, or it is unreadable after a walk-state version change. An unbroken walk would continue at `<ask>` with its counter carried, and its writer would write the round's revision note. The rebuilt start gives the writer the extend prompt (`graphscene/src/graphscene/engine/transitions.py` sets `draft.prompts` only through an edge), so no note is written. That round then becomes a new "fresh budget" base for `rebuild_resume` as well, and the loop gets up to five more rounds. This matches `plugin/instructions/task_plan_writing_instructions_autonomous.md` → **The round cap's counter.** (*"an **extend** from answers … each get the full five rounds"*), so it is today's documented behaviour. It is still a gap against the task prompt's *"A rebuilt walk takes its loop budgets from the round files, so a resume never resets a cap"*. Either seed only a cap-park pair's start at 0 (a `plan_round`/`ui_review`-raised `Planning escalated at … (cap)` pair) and treat a writer-question pair on a lost walk as a rebuild, or name this case under *"What this task does not do"* with that corpus line as its basis.

## Nice to Have
1. **`task_8_plan.md` → `**Verification:**` — `git diff --stat -- …re_entry.py cli/test/flow-walker-ui-and-reentry.test.mjs` has no base.** It compares the working tree with the index, so once the unit's changes are staged or committed it prints nothing whatever the task did. Give it a base, for example the branch's merge base with `dev`, or the commit before the unit.

## Incidental findings (not gating)
1. Round 1's Should Fix items 2 (E5 is too narrow to reach the corpus's *"`start` begins the counter at 0"* statements), 3 (a `stop` answer's consumed index is never reported on exit `2`) and 4 (`<merge-base>` undefined in `task_13_plan.md`) are unchanged in this revision. They were not gating and are recorded here only as leads.
