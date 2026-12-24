# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **Story index → `## Scope register` and `task_14_plan.md` — two sentences of `docs/watcher.md` stay incomplete about the new `paused` / `unfinished` case.** Every line the register's command prints lies in a row. The command does not reach the first site below, and Task 14 does not cover the second:
   - The status table's `paused` row lists the finished ledgers that end `paused`: a docs catalog run's closing steps or, *"on the other two engines, a configured end-of-run check"*. Held commits are a further cause, with no check configured. Task 14 adds the case to the `completed` row only. The site has no register row.
   - The exit table's row `3` (register row 37) says the same of a stop over a finished ledger: *"on a task run or a user-review round a configured end-of-run check"*. Task 14 edits this row only for `stopped: park` and the `held:` line.

   Fix: name both sentences in Task 14's two `docs/watcher.md` bullets, add a `change` row for the `paused` row, and add the alternative `stopped on any kind but` to the derivation command's pattern. Run read-only in this review, that alternative adds the `paused` row and otherwise reaches only step 7 and the `completed` row, which have rows already.
