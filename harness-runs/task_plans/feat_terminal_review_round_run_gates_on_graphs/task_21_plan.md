### Task 21 — Document how a typed round takes its gates

**Goal:** `docs/cli.md` §5 tells a user how the gates of a user-review round typed in a terminal run, what they are asked, what happens to their own changes, and which parts of the round still follow the session's instructions.

**Depends on:** Tasks 1 to 11. Describe what their tests hold, the known cases that cannot be told apart included. The behaviour:

- After the updated UI-test plan the session runs the interactive tests, ticks `R4`, and the flow host takes the gates. With `R4` skipped or `phases.qa` off it goes straight on. The user types nothing in between.
- The gates run without a sandbox. A gate round that outlasts one call runs on and is collected by the next. A round that was running or had finished when the session ended is taken up when the command is typed again.
- A failed gate round gets a test fix plan, which is written, reviewed and committed. Each of its fixes is implemented and reviewed layer by layer, and committed. Then the gates run again, five times at most.
- After `RG` is ticked the same session goes on, from its instructions, with the documentation phase and the closing steps. The round gets no end-of-run checks.

**The model to follow** is the text on a task run's gates under **A task run typed in a terminal**. Point to it where the two behave alike, and state what differs: the reviews of the fixes, the round in every name, and the newer review file.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5's list of who runs each script, the sentence that says what *All* means in the `reason:` table, and the paragraph on STOP, PAUSE and the kill switch during a gate round, which today speaks of a task run alone.
- [ ] **A user-review round typed in a terminal**: the walk, what follows the fixes, and the questions of the gates with what each answer does: a question or a blocker of an agent, a plan with nothing to fix, a plan review or a fix's reviews that keep failing, the fifth failed round and how to have it run again (the round's `.verdict` file), a gate script that could not start, a workflow change, and a failed commit or a held push.
- [ ] **Your own changes while the gates run.**: the plan's own files by path, `<branch>_review_<n>_round_<j>.md` and its two folders, a file both changed, an interrupted plan and an interrupted fix, a review file or the task prompt edited, and a newer review file, which waits until the gates have passed. Say that a gate result covers the user's uncommitted changes while the branch holds only what is committed, so commit them or put them away first. Replace **Your own changes after the fixes.** by what holds after the gates.
- [ ] **When the run cannot tell your edit from its own.**: a list for the gates. **Changing routes.** and **Starting again.**: what a headless run does with uncommitted changes when it takes over during the gates, what is not repeated, and which round a typed command goes on with.

**Verification:**

- Each statement on the user's changes has a case in `test_terminal_review_gates_users_changes.py` or `test_terminal_review_gates_interruptions.py` that shows it.
- `git grep -nE "UI-test plan is updated|the flow host's part|gates" -- docs/cli.md`: no sentence still ends the flow host's part of a round at the update.
- Every command a user runs stands in a fenced block of its own.

**Deviations from plan:**

- Evidence downgrade: the two named suites were read, not run; they are deferred to the Run gates phase. The statements on the user's changes rest on reading their cases, except these, which no case in either suite shows:
  - A newer review file added during the interactive tests, or beside a gate step when the command is typed again: `test_terminal_round_starts.py`.
  - A test fix plan index of the user's own that a commit holds is taken for a finished gate round: the docstring of `host/gate_units.py`, and the same sentence under the task run.
  - A file a git filter applies to is left as it is and asked about: the docstring of `host/terminal_gates.py`.
  - A headless run puts files back after the answer about a fifth failed review, and puts nothing back after one about a failed commit: `host/loop_run.py` → `start_fix_drive`. The suite shows only that a blocked attempt's files are committed.
  - What the session's own commits take during the interactive tests and after the gates: the session's instructions and the header of `commit-on-branch.sh`.
- **Your own changes after the fixes.** became two items, not one: what holds after the gates, and a short one on the interactive tests, whose fixes the session still commits with the user's uncommitted files.
