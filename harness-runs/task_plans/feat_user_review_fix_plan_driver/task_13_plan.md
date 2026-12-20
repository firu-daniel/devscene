### Task 13 — Document fix planning in the flow host's README

**Goal:** Make the package's README say that the driver plans a round's fixes, how, and where the engine session takes over.

**Depends on:** Tasks 3 to 10, which built it. What to describe: the `user_review` engine's table has one row, flow `user_review_fix_planning`, owning `R1` and `R2`, narrating `[fixplan-drive] `. It commits the lessons, then the draft, before any review; commits every review round, the passing one with `R1` ticked; then commits the plan with the review file and `R2` ticked. The drive hands off at `R3` on a new round.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## The layers`: add the new modules' public names to the `host` and `records` rows.
- [ ] Replace every statement that the driver does a round's start only, that the engine's table is empty, or that a round hands off at `R1`: in `## What it is`, **The run driver.**, **A user-review round's start.**, **The phase table.** and `## The command line`'s `--engine` row. Grep for `R1`, `no rows`, `start only` and `fix planning` to find them.
- [ ] Add a paragraph **A user-review round's fix planning.** after the round's start. State the order of commits; where a drive enters, in Task 5's order of rules; that a plan counts as written once it is in `HEAD`; how the limit is counted after a lost walk, from the answers record `fix_plan_<N>_answers.md`; which answers reach the writer and when one is consumed; what the working-tree check leaves out after an interrupted drive; and that a pause or a time stop falls only before an agent starts. Point at each module's docstring for the rest.
- [ ] Checks 6, 7, 10, 11, 14 and 15: add the flow where a check names its graphs, tables or sources. Add the answers record to the list of files the driver writes. In **Resuming a round.**, add `rebuild_resume`'s `budget_start`.

**Verification:**

- Every module, function and file the new text names exists under that name.
- `git grep -nE "phase table is empty|round's start only|next: R1" -- devscene-flow-host/README.md` gives no hit.
