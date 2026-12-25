### Task 16 — Take the task run's start out of the shared session modules

**Goal:** The shared modules a session reads describe only what a session still does: `terminal_walk.md` serves a task run too, and the ledger, pause and screen modules no longer give the task engine's session steps the flow host owns.

**What is true.** For a task run the flow host creates the ledger, runs the screen, flips `P0` to `P3`, commits the plan rounds, and pauses during planning. The session of a user-review round still does all of this for its own round. `action: done` of a task run prints `next: <entry>`, the ledger's first open entry, or no such line when none is open.

**Where this task stops.** The planning instructions are Task 18's and the implementation fork is Task 17's.

### Targets

- `plugin/instructions/terminal_walk.md`
- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/prompt_injection_screen.md`

**Work:**

- [ ] `terminal_walk.md`: the `action: done` rule names the `next:` line beside `summary:`. The bounds cover any flow: never edit a file the run writes, a plan, review, ledger, checklist or document included, except the `return_file:` and `answer_file:` paths printed. The committing bound holds while the walk runs, since a task run's session commits afterwards.
- [ ] `autonomous_pause_and_ledger.md` §1.4, §1.5 and §1.7: the task engine's ledger exists when the session first reads it, so its creation steps, `P0` handling and the planner row of the flip table go, and step 4's `P1` and `P2` bullets keep only what a fix plan's `R1` needs. §1.3's templates, §1.6 and §1.8 stay word for word: the flow host's ledger templates are copied from the first, and tests pin the second.
- [ ] The same file §2.2, §2.3 and §2.5: **Planning artifacts only** and **A round's set.** name the fix-plan fork alone.
- [ ] `prompt_injection_screen.md`: the session's steps are a user-review round's alone. The script call reads `--engine user_review`, step 5 hands over to the fix-plan fork, and one sentence says that the flow host runs the screen for the `task` and `docs` engines. `### The reviewer's dispatch block` keeps its text and its three engines, because every route cuts the prompt from it.

**Verification:**

- `git grep -n "Override 2" -- plugin/instructions/autonomous_pause_and_ledger.md` names the fix-plan fork's section only.
- `git diff` shows no change inside §1.3's two fenced templates, §1.6 or §1.8, nor inside the fenced dispatch block.
- Every sentence a user-review round's session acts on is still there: its re-seed, its `R0` rules and its partial commit.
