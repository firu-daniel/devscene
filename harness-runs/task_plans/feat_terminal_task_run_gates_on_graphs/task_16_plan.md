### Task 16 — Give the session the wait and the second start

**Goal:** The session of a typed task run knows what to do on `action: wait`, runs the interactive tests when the flow host hands them over, then starts the flow host again for the gates, with nothing typed by the user in between.

**Depends on:** Task 9. What the session meets:

- `action: wait`, with `waiting_for:` and `then:`, while a gate round runs. Nothing is owed: it issues `then:`.
- `action: done` with `next: E` when the interactive tests are open. The first command, issued again once `E` is ticked, goes on to the gates.
- `action: done` with a later entry, `next: Dd` for example, once the gates passed. With the interactive tests skipped, `next: E` never comes.

**Where this task stops.** The orchestration instructions are Task 17's.

### Targets

- `plugin/instructions/terminal_walk.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/commands/branch-start-plan-autonomous.md`

**Work:**

- [ ] `terminal_walk.md` → `## The actions`: **`action: wait`** — print the `waiting_for:` line and issue `then:` at once. Never start, stop or look at the gates, sleep, set a `Monitor` or end the turn. There is no limit to how often it comes.
- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`: step 3 goes by the `next:` line and hands back to the calling command. `E`: go to that command's step for the interactive tests. Any later entry: go to its step for the closing steps. No `next:` line: as today. There is no approval gate at any of these. The section names no other fork: the calling command loads the file each of its steps needs. The lead sentence and the title cover the gates.
- [ ] The same file → `## Clarification channel`: the flow host writes and reads a `Phase G` pair in a typed task run. The item on such origins keeps its rule for a user-review round's session. No heading changes.
- [ ] `branch-start-plan-autonomous.md`: `## Context` and `## Steps` say which parts are the flow host's, the gates included, and which the session's, the interactive tests and the closing steps. The command holds the loop: step 5 starts the flow host and stays step 5; a step for the interactive tests follows the orchestration fork for them and, once `E` is resolved, goes back to step 5, which issues the first command again; a step for the closing steps follows the same fork from the entry the `next:` line named. The passage on observations covers the `note:` lines of every call.

**Verification:**

- Followed literally, the three files take a run from the first command to the closing steps in each of three cases, with one typed command: interactive tests on, turned off, and on with no UI-test plan on the branch.
- Every sentence is an instruction its reader acts on, and no file tells the session to start a gate.
- `git grep -n "plan_orchestration_instructions_autonomous" -- plugin/instructions/task_plan_writing_instructions_autonomous.md` finds nothing.
- The tree guards these files select pass, each run through the single-file command.
