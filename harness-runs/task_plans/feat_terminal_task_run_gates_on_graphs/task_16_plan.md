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
- [ ] `task_plan_writing_instructions_autonomous.md` → `## The session's part`: step 3 goes by the `next:` line. `E`: run the interactive tests as the orchestration fork states, and once `E` is resolved issue the first command again and go on from step 2. Any later entry: go on with the closing steps. No `next:` line: as today. There is no approval gate at any of these. The lead sentence and the title cover the gates.
- [ ] The same file → `## Clarification channel`: the flow host writes and reads a `Phase G` pair in a typed task run. The item on such origins keeps its rule for a user-review round's session. No heading changes.
- [ ] `branch-start-plan-autonomous.md`: `## Context` and `## Steps` say which parts are the flow host's, the gates included, and which the session's, the interactive tests and the closing steps. The passage on observations covers the `note:` lines of every call.

**Verification:**

- Followed literally, the three files take a run from the first command to the closing steps in each of three cases, with one typed command: interactive tests on, turned off, and on with no UI-test plan on the branch.
- Every sentence is an instruction its reader acts on, and no file tells the session to start a gate.
- The tree guards these files select pass, each run through the single-file command.
