### Task 27 — Say in the plugin's flow documents how a typed round runs

**Goal:** `AUTONOMOUS_FLOW.md` and its whiteboard version say which part of a user-review round typed in a terminal the flow host drives, and which part its session still does.

**Depends on:** Tasks 22 to 26. **What to describe:** the round's command calls the main checkout's `flow-walker.sh`. The flow host checks for the review file, writes the round's ledger, runs the screen, checks the tree, and has the fix plan written, reviewed and committed. The session starts the agents it is told to start and talks to the user. From `R3` on the same session goes on from its instructions, and the round gets no end-of-run checks.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md` → `## The wiring table`: the rows of the hands-on-review entry point, the screen, the fix-plan core with its files, and every row that names who reads `terminal_walk.md` or runs `flow-walker.sh`. The fix-plan core has one fork, the supervised one, and the autonomous file holds a session's part.
- [ ] The same file, `## Improvement observations` and any other section that gives a typed round's session a step before `R3`.
- [ ] The whiteboard: the sentence on who orchestrates which flow, and the one on the instruction families' exceptions.

**Verification:**

- `git grep -nE "user-review round" -- plugin/docs` shows no sentence that gives the session the round's start or its planning.
- What the documents say of a headless round, a task run and a docs catalog run is unchanged.
