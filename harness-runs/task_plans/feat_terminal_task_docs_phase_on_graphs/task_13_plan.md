### Task 13 — Hand the session the run after the docs phase

**Goal:** The session of a typed task run knows that the flow host also does the documentation phase, and takes the run over at the first closing step after it.

**Depends on:** Task 6. What the session meets: `action: done` with `next: E` when the interactive tests are open, as today. Once they are done, the first command issued again goes through the gates and the documentation phase and ends in `action: done` with a later entry, `next: Ds` as a rule. With the phase off for the run nothing else changes. The actions printed are the ones it already knows, so `terminal_walk.md` stays as it is.

**Where this task stops.** The orchestration instructions are Task 14's.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`

**Work:**

- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`: the flow host takes the documentation phase too, and a later entry on the `next:` line means that the gates have passed and that phase is over. The title names the phase.
- [ ] The same file → `## Clarification channel`: the part of a typed task run the flow host drives includes the documentation phase, in the sentence on who writes question files and wherever the part is listed. No heading changes.
- [ ] `branch-start-plan-autonomous.md`: the frontmatter's `description:`, `## Context`, step 5 and the passage on observations count the documentation phase among the flow host's parts. The closing steps after it stay the session's.

**Verification:**

- Followed literally, the two files take a run from the first command to the branch statistics with one typed command in each of four cases: interactive tests on or off, documentation phase on or off.
- Every sentence is an instruction its reader acts on, and no file tells the session to survey, write, review or commit a document.
- The tree guards these files select pass, each run through the single-file command.
