### Task 17 — Show the docs catalog section in `/devscene:branch-status`

**Goal:** Have the focused status view print the docs catalog run's outcome and owed items, labelled as that run's, beside those of the branch's other sections.

**Depends on:** Task 4, whose section is headed exactly `## Docs catalog run`, holds one `**Outcome:** ` line and a `### Owed before branch merge` block, and has no `### Owed after branch merge`. Task 12, whose log line for a docs run stopped before its closing steps holds the words `the run's closing steps are still owed`.

### Targets

- `plugin/commands/branch-status.md`

**Work:**

- [ ] Step 4, **Run summary**, the sections bullet: take a section headed exactly `## Docs catalog run` too, in file order. A file with none of the three kinds prints `Run summary: <state_dir>/run_summaries/<branch>.md holds no task-run, user-review or docs-catalog section`. A file with only some kinds prints those and says nothing about the others.
- [ ] The printing bullets: the section's first line is `Run summary (docs catalog run): <state_dir>/run_summaries/<branch>.md`. Its outcome and its `Owed before merge:` items follow the rules already there. When the **Owed after branch merge** heading is absent, print no `Owed after merge` line for it, as for a round's.
- [ ] The absent-file line becomes `Run summary: none on <source> yet — a task run, a user-review round or a docs catalog run writes its section when it completes`. Task 19 quotes this line in `docs/remote-execution.md`.
- [ ] Step 6, the `unfinished` bullet: add a case, tested first. When the newest `paused (unfinished)` line contains `the run's closing steps are still owed`, say every checklist entry is done, so there is no `[ ]` entry to name, and that the resume writes the run's summary section where the branch has none and runs the end-of-run checks. Correct the count of cases the bullet announces.

**Verification:**

- Walk the step by hand over four files: a docs section alone, a task run's and a docs one, all three kinds, and none. Each prints what the bullets say, and the first is no error.
- The output for a file with no docs section is unchanged but for the two reworded lines.
