### Task 30 — Document how a user-review round typed in a terminal runs

**Goal:** `docs/cli.md` tells an operator how to type a user-review round, what it asks, what ends it, and which part still follows the session's instructions.

**Depends on:** every earlier task. **What to describe:** `/devscene:branch-start-user-review-fix-autonomous` calls the main checkout's `flow-walker.sh run --engine user_review`, then `returned` after each set of agents. The flow host checks for the review file, writes the round's ledger, screens the review files and the task prompt, checks the tree, and has the fix plan written, reviewed and committed. Then the same session goes on with the fixes and everything after them, from its instructions, and the round gets no end-of-run checks.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5, after **A task run typed in a terminal.**: a paragraph **A user-review round typed in a terminal.** in the same shape, with the command in its own fenced block. It says what is asked: a missing review file, uncommitted changes at the start, a writer's questions, the round limit, a failed commit or push.
- [ ] What ends the round without a question: an unsafe file, with every file the message may name; STOP, PAUSE, the kill switch and an overload, with the file to delete and the command to type again. The `reason:` table says which reasons a round has.
- [ ] The user's own changes: the run asks before it commits or puts back one, `lessons.md` included; an edited review file or task prompt is screened first; a newer review file dropped during the planning starts the newer round. Then the cases it cannot tell from its own: a file its agent is writing at that moment, an edit between a killed call and the next, and one made after a headless run was killed. Say to commit such an edit first.
- [ ] Changing routes and starting again; what follows the committed plan and that the interactive tests stay open; and the missing environment, with `bash <scriptsDir>/flow-host-provision.sh` in its own fenced block, as the other two paragraphs have it.
- [ ] The paragraph on the two families of scripts, and §6 where it says who runs the gates: who runs `flow-walker.sh`, `prompt-injection-screen.sh` and `run-summary.sh` in such a round.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each case Task 14's suite asserts as not told apart is in the list, and no other.
- `docs/config.md` needs no change: it already says that a user-review round typed in a terminal gets no end-of-run checks.

**Deviations from plan:**

- The plan lists a failed push among the questions. The run asks only about a push that was refused or held, or whose remote branch is gone; one that failed for another reason goes out with the next push (`devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` → `push_outcome`). The paragraph says so.
