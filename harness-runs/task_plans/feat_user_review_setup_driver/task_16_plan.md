### Task 16 — Document a driven round and the plan update in the developer documents

**Goal:** Make the developer documents say what the run driver does in a user-review round, and that a headless round updates the UI-test plan.

**Depends on:** Tasks 2 and 3 (the entry `RU` and the split of Phase QA), Task 10 (the drive), Task 12 (the launch).

**The facts to document.**

- With `execution.scriptDrivenPlanning` on, every headless user-review launch, local or in a GitHub job, runs `devscene-run-driver --engine user_review` first. It walks `user_review_setup`: the review file, the round's ledger, the screen, the working tree. The engine session then continues at the ledger's first open entry, its prompt saying `THE RUN DRIVER STARTED THIS ROUND`. `next: done` launches no session.
- The round's ledger replaces a task run's or an older round's and keeps the screening records. The graph-change question is asked only within a round.
- `RU` is the UI-test plan update, seeded `[-]` only when `phases.qa` is `false`. `R4` is the QA run, also seeded `[-]` in a headless round. Both hold with the setting on or off.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/github-run-control.md`
- `docs/instruction-files.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/watcher.md` → `### Script-driven planning (opt-in pilot)`: where the driver runs, when a launch takes it, the new off reason `the engine is '<engine>', not 'task' or 'user_review'`, and the sequence for a round. Add a row for `flows/user_review_setup.graph.json` to the shipped-files table.
- [ ] `docs/remote-execution.md`: a headless round skips only the QA run and still updates the plan, `RU` is not skipped, the Done summary says what happened to the plan, and a job's rounds take the driver on the same terms as its task runs.
- [ ] `docs/github-run-control.md` → **The progress comment.**: a round's *Branch review* is done once `RU`, `R4` and `RG` are.
- [ ] `docs/instruction-files.md`:
  - the `[-]` lists, and the line on what `remote-skipped: qa` does not reach, gain `RU`;
  - the table of template readers: `ledger_creation.py` and `core_agreement.py` now read both engines' blocks;
  - the `screen_review` citers gain the new graph and its `scripts/` copy;
  - the fixes-loop notes say that QA.0 has its own gate and entry, and why.
- [ ] `docs/flow-graph-walker.md`: a dated decision record after the end-of-run checks, in its neighbours' form, with the reason for each: a separate setup graph rather than a shared one; an empty phase table; the graph-change gate skipped for another run's ledger; a saved setup walk dropped when a new round starts; unread answers held on a park; the observations file left out of the tree check; no end-of-run checks. State what no real run has shown yet.

**Verification:**

- Re-run the commands of the story index's `## Scope register`: each file they reach that names Task 16 carries its change.
- `git grep -nw "R4" -- docs/instruction-files.md docs/remote-execution.md docs/github-run-control.md` shows no line that still gives `R4` the plan update.
- Earlier dated records in `docs/flow-graph-walker.md` are unchanged, and the tree guards these files select pass.

**Deviations from plan:**

- **Assumption:** the recorded reason for a separate setup graph (one shared graph would branch on the engine twice, and a change to a round's start would change a task run's graph digest) was derived from the two graphs and the graph-change gate, because no plan file states one. It is one sentence of `docs/flow-graph-walker.md`, so it is reversible.
- `docs/watcher.md` also changed outside the two named places: step 7, the `paused` row and the driver's exit table now limit the owed end-of-run checks to a task run, which Task 12 made true.
