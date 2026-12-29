### Task 26 — Send the session to the fixes and back

**Goal:** The command and the two files it loads first send the session to a failed round's fixes when the flow host says so, and back to the flow host after the last one, as often as rounds fail.

**What the flow host prints.** After a failed round: `action: done`, `next: E`, and `findings: <absolute path of the round's merged index>`. After the last fix the session issues the first command again, and the flow host starts the next round. A `next: E` without fixes to make does not occur in a task run.

**Depends on:** Task 16. Task 27 writes the file step 6 of the command reads.

### Targets

- `plugin/commands/branch-start-plan-autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/terminal_walk.md`

**Work:**

- [ ] The command: its `## Context` and `description:` say that the flow host runs the interactive tests too and that the fixes of a failed round are the session's. Step 6 becomes: when step 5 ended at `next: E`, keep the path of the `findings:` line, follow the orchestration fork for the fixes of that list alone, then go back to step 5 at once and issue the first command again, asking the user nothing. This repeats for every failed round. Where the fixes halt, end as that file states and do not go back.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`: the opening sentence and step 3 say the same. In its clarification section, the sentence on which part of a run typed in a terminal the flow host drives now covers a task run's interactive tests, and still leaves out a user-review round's.
- [ ] `terminal_walk.md`: `action: done` may carry a `findings:` line, which names the list the citing flow has the session fix. `action: wait` names two things a run waits for, the gates and a server that is starting, and its prohibitions cover both.
- [ ] Keep each rule once. Text for the reader who runs the flow only: no account of how the flow host works.

**Verification:**

- `grep -rn "next: E" plugin` shows the same meaning everywhere.
- The user-review and docs flows cite `terminal_walk.md` too, and nothing in it is now wrong for them.
