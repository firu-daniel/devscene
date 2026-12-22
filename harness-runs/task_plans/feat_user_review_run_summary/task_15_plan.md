### Task 15 — Show every section's outcome and owed items in `/devscene:branch-status`

**Goal:** For one branch, print the outcome and the owed items of the task run's section and of each round's, each under the name of the run it belongs to.

**Depends on:** Task 8, which fixes what a round's section holds: the heading line `## User-review round <n>`, one line opening `**Outcome:** `, and `### Owed before branch merge`. It has no `### Owed after branch merge`, because those reports are the task run's.

**Why every section.** A finished round does not settle what the task run or an earlier round left owed, so the newest section alone would hide open items.

### Targets

- `plugin/commands/branch-status.md`

**Work:**

- [ ] In **Run summary (focused single-branch view only; read-only).**, define the sections: each runs from a line that is exactly `## Task run`, or `## User-review round <n>` with a decimal `<n>`, to the next line opening `## ` or the end of the file. Take them all, in file order. Any other `## ` section is not read.
- [ ] Per section, print the lines the command prints today, under a label of its own: `Run summary (task run): <path>` or `Run summary (user-review round <n>): <path>`, then `Outcome:`, `Owed before merge:` and `Owed after merge:` by the present rules, verbatim. For a round's section with no `### Owed after branch merge`, print no `Owed after merge` line; for the task run's keep `Owed after merge: not stated`.
- [ ] Remove the clause that says a user-review round adds no section. A file with only one kind of section prints that kind and nothing about the other. A file with neither prints one line, `Run summary: <state_dir>/run_summaries/<branch>.md holds no task-run or user-review section`.
- [ ] The absent-file line becomes `Run summary: none on <source> yet — a task run or a user-review round writes its section when it completes`.

**Verification:**

- Walk the bullet by hand over four files: the task run alone, a round alone, the task run with rounds 1 and 2, and neither. Each printed line is stated by the text, and each owed item appears under its own run.
- `grep -rn "adds no section" plugin` finds nothing.
- The command still reads the file once and writes nothing.
