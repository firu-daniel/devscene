# Architecture review — round 2

verdict: PASS
review_mode: converging

## Incidental findings (not gating)
- **`task_5_plan.md` / `task_1_plan.md` — the copied "stopping the run is not an answer" sentence carries `<state_dir>/STOP`.** Task 5 copies that sentence byte for byte into `not_fixable_park.md`, and the template's `<…>` tokens are replaced in one pass. The plan does not say whether `<state_dir>` is one of the substituted tokens. If it is not, the question file a person reads shows the literal `<state_dir>/STOP` instead of the configured path. This is rendering correctness rather than layering, so it is a lead for the end-of-branch reviewers.
- **`task_9_plan.md` check (8) — only the two route bullets are held equal.** Task 5's template now also copies two sentences from the core byte for byte, and no check holds them equal (`harness-runs/lessons.md` → *Agent prose*: one rule stated in two places ships with the check that holds them aligned). Round 1's single Phase D sentence had the same gap, so this is not new to this round. It is plan structure, outside this lens.
