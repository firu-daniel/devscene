### 1. Give each session its own dispatch allowance in the fixes of a failed test round

**File:** `plugin/instructions/user_review_fixes_instructions_autonomous.md`, the first bullet of the opening, at "**without its reset of the dispatch count**: never write `0` to `<state_dir>/.dispatch_counter`"
**Class:** Wrong behaviour
**Failure:** If a session dispatches a fix of a failed test round while `<state_dir>/.dispatch_counter` stands at 450 or more, then it halts with `Halted: exceeded MAX_TOTAL_DISPATCHES`, and every later start of the command halts at the same fix, so the round never finishes.

**Problem.** The fork runs `## Safety contract — applies before EVERY Agent dispatch` of `plugin/instructions/user_review_fixes_instructions_core.md`. Step 2 of that contract adds 1 to the number in `.dispatch_counter`, halts when it is above `MAX_TOTAL_DISPATCHES`, and says "Stop the session". The core's `## Setup (once per session)` sets that limit to 450, "the ceiling on Agent dispatches across the session", and writes `0` to the counter first.

This branch takes the write of `0` out and keeps the limit. The number compared is therefore no longer the session's. It counts everything since the round's fixes were last started, over all sessions:

- each implementer and each layer reviewer of the round's own fixes;
- the UI-test plan's writer;
- one tester per open test in every test round;
- the implementers and reviewers of every earlier failed test round's fixes.

**Why no later start helps.** The flow host resets the counter for a round in two places only: when it starts the fix planning (`devscene-flow-host/src/devscene_flow_host/host/fix_plan_run.py`, at `counter.reset()`) and when it starts the fixes of `R3` (`devscene-flow-host/src/devscene_flow_host/host/loop_run.py` → `_run_walk`, at `elif not resuming:`). Both are resolved once the tests run. Each row a `run` passes from then on creates the file only when it is missing, for example `host/setup_run.py`, `host/ui_test_plan_run.py` and `host/interactive_tests_run.py` → `_walk`, at `if not (worktree / state_dir / DISPATCH_COUNTER_FILE).is_file()`. So the next `run` finds the open list, hands it over again, and the session's first dispatch exceeds the limit again. The halt tells the user to look for a stuck loop. It does not name the counter file.

**Why it is reachable.** The flow host has no limit of its own (`host/run_control.py` → `planning_limits`, `dispatch_cap=None`), so nothing stops the number before the session meets it. One layer of one fix costs at least two dispatches, and up to ten. A round with 40 findings over two layers each spends 160 when every review passes at once and 320 when each needs one more pass. Three test rounds over 50 open tests add up to 150.

**Before this branch** the session ran the core's Setup whole, so each session began at 0. A halt at the limit was left by typing the command again. The task prompt asks that an interrupted round, started again, goes on from there.

**What this rests on.** Read in the files above, not executed: no session was driven past 450 dispatches.

**Fix.** Keep the counter running, because its number is part of each dispatch-additions key (`plugin/instructions/dispatch_discipline_instructions.md` → `## The entry format`) and must not repeat within the round. Compare the limit with this session's own dispatches instead. In `plugin/instructions/user_review_fixes_instructions_autonomous.md`:

1. Replace the first bullet of the opening with:

   ```markdown
   - `## Setup (once per session)`, **without its reset of the dispatch count**: never write `0` to `<state_dir>/.dispatch_counter`. The first time a `findings:` line sends this session here, read the number in that file, `0` when it is absent, and keep it as this session's start for every later list too;
   ```

2. Replace the second bullet of the opening with:

   ```markdown
   - `## Safety contract — applies before EVERY Agent dispatch`, with one change to its step 2: halt when `total_dispatches` less this session's start is above `MAX_TOTAL_DISPATCHES`. The heartbeat keeps showing `total_dispatches` itself;
   ```

3. In `## What this file does NOT redefine`, replace the bullet that opens "The core's `## Setup (once per session)` does not reset the dispatch count" with:

   ```markdown
   - The core's `## Setup (once per session)` does not reset the dispatch count, `MAX_TOTAL_DISPATCHES` limits the dispatches since this session's start, and the three QA placeholders come from the `findings:` path.
   ```

Change neither core: the semi-autonomous fork runs the same Setup and safety contract with the reset. Write no number for the limit into the fork, since the core's Setup sets it.

**Verification.**

- `grep -n "this session's start" plugin/instructions/user_review_fixes_instructions_autonomous.md` finds the two bullets of the opening and the one under `## What this file does NOT redefine`.
- `grep -n "450" plugin/instructions/user_review_fixes_instructions_autonomous.md` finds nothing.
- `git diff --stat` names neither core.
