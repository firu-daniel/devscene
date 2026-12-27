### Task 19 — Document how a typed round updates its UI-test plan

**Goal:** `docs/cli.md` tells an operator how the UI-test plan update of a user-review round typed in a terminal runs, what is asked, what happens to their own changes, and which part of the round still follows the session's instructions.

**Depends on:** every earlier task. **What to describe:** where `phases.qa` is on, the flow host goes straight on after the last fix. One agent, started by the session, updates the plan for the round's fixes. The flow host commits and pushes a changed plan together with the tick of `RU`, or ticks `RU` alone when there is nothing to add or no UI. Then the session goes on from its own instructions with the interactive tests, the gates, the documentation phase and the closing steps, their fixes included, and the round gets no end-of-run checks. A round whose interactive tests a headless run marked skipped still has its plan updated.

### Targets

- `docs/cli.md`

**Work:**

- [ ] §5, **A user-review round typed in a terminal.**, the opening paragraphs and **What follows the fixes.**: where the flow host's part ends now, and what the session still does itself. The sentence on what *All* means under the `reason:` table.
- [ ] **What you are asked** and **What ends the round with no question**: the agent's questions, its blocker, a plan that was changed under the update too often, a failed commit, a held push. After STOP or the kill switch the finished update is committed by the next run; after an overload the agent is started again; PAUSE waits for the update's commit.
- [ ] **Your own changes while the UI-test plan is updated.**, new: a plan file you changed is asked about before the agent starts, and nothing else is. An edited review file or task prompt is screened, and an update already committed is not made again. A newer review file waits until the older round's update is done, also when you answer a question of the update or type the command again before that. Its round starts when you type the command after that. **Your own changes after the fixes.** now speaks of what follows the update.
- [ ] **When the run cannot tell your edit from its own**: the cases Task 9's suite lists for the update, each with what happens to the edit and whether a copy is kept.
- [ ] **Changing routes** and **Starting again**: an interrupted update starts again from the committed plan, a committed one is not repeated, and once `RU` is ticked the session goes on at the first open entry.

**Verification:**

- Every case Task 9's suite asserts as not told apart is in the list, and no other.
- Every command an operator types stands in a fenced block, one command per line.
- `docs/config.md` needs no change: it already says that a round typed in a terminal gets no end-of-run checks.
