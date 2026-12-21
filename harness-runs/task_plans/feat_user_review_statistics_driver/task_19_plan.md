### Task 19 — Record the round's closing-entry decision in `docs/flow-graph-walker.md`

**Goal:** Add the dated decision record for this branch beside the other user-review driver decisions, with what a real run has not yet shown.

**Depends on:**

- Task 4, the round's closing entries `R5d`, `R5s`, `R5o`, `R5c` and `R5`, in run order. A ticked one is resolved: written, nothing to write, or failed with the cause logged. No closing step blocks the round, and no resume repeats a resolved one. `phases.docs` `false` seeds `R5d` `[-]`.
- Task 10's re-entry rule: a saved `Call` at `commit` while `HEAD` keeps `R5s` open writes the file again, so a stop never commits a file the next checkout may not hold.
- Task 13's row, `user_review_branch_statistics`, owning `R5s`, last in the user-review table. It hands off at `R5d` while that is open and at `R5o` after the statistics. The setup row's tree check leaves the statistics file out while `HEAD` has `RG` resolved and `R5s` open.
- Tasks 14 and 15, the suites that show it with stubbed agents.

**Where this task stops.** Every earlier dated paragraph stays as written: decision records are not edited. Nothing here is a measured figure, so it states none.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **The decision.** After the `feat_user_review_test_fix_loop_driver` decision and its **Not yet run.** paragraph, add **Decision 2026-12-21 (`feat_user_review_statistics_driver`).**
  - A round's closing steps each have their own ledger entry, on the driver and in the engine session alike. With `execution.scriptDrivenPlanning` on, the run driver updates a headless round's branch statistics and nothing else of the closing phase.
  - When the statistics cannot be written, the cause is logged, `R5s` is ticked and the round goes on without parking.
  - A stop, a pause, the kill switch, an overload or a lost drive before the commit leads to the file being written again by the next launch. After the commit, no launch writes it again.
  - A GitHub job whose remaining time does not fit the writer stops cleanly before it, and the next job continues there.
  - The engine session starts at the entry the driver handed off at and runs every later closing step, ending with the Done summary. That summary reports the driver's statistics commit, or says that none was written and why.
  - Name the graph, the row, its prefix and the two suites.
- [ ] **Not yet run.** A paragraph in the form of its neighbours. It names what no real run has shown yet, locally or in a GitHub job: the driver's statistics commit on a real round; a session entering at `R5o` that runs no docs phase and no writer, and ends with the Done summary's statistics bullet read from that commit; a job stopped on its time budget before the writer, continued by the next job; and a round with `phases.docs` on handed off at `R5d`.

**Verification:**

- `git diff docs/flow-graph-walker.md` adds lines only, with no earlier paragraph edited.
- Every id, graph name, prefix and suite name in the new paragraphs matches the one Tasks 4, 13, 14 and 15 define.

**Deviations from plan:**

- Added a `This supersedes` list naming the Run gates decision's *"`R5` on a new round"* hand-off, as the neighbouring decisions carry one; lines added only, no earlier paragraph edited.
- Each decision bullet carries a **Reason:** (and one **Cost:**), drawn from the story index's `## Context` and top risks, and from the plugin's D.1 and fork text, to match the neighbouring decisions' schema.
- **Assumption:** the new decision sits under its own `### A user-review round's closing entries` heading, as each earlier user-review driver decision does. It is reversible by moving the heading.
