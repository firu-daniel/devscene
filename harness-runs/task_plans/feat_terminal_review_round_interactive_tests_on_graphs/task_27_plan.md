### Task 27 — Document how a typed round takes its interactive tests

**Goal:** The user documentation says how the interactive tests of a user-review round typed in a terminal run, what the run asks, whose changes are safe, and that the fixes still follow the session's instructions. The decisions are on record.

**Depends on:** Tasks 1 to 25, whose behaviour it describes.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/cli.md`, **A user-review round typed in a terminal**: the item on the interactive tests is rewritten. The run starts the dev server, unsandboxed, and one tester at a time; ticks and commits each pass; commits a failed test round's findings as one list; the session has them fixed and the next test round starts, with nothing typed. The limit of three failed test rounds counts this round's own. The other questions, STOP and PAUSE, and an edited or newer review file are as in the round's other parts.
- [ ] The same section, on the user's changes: in a run copy and in the main checkout the flow host neither discards nor commits them during the tests. Name the cases it cannot tell apart: a file in the test round's folder under a name of the test that goes out, one where the merged list is written, both moved to a named copy, and an edit of a tester's file while that tester is out. The session's commits of the fixes take every changed file in the checkout.
- [ ] The passages on starting again, on taking over by a headless run or on another machine, on the end of the round (blocked tests and an unchecked server, told also by another session) and on using a checkout again, where `docs/cli.md` speaks of the notes, the report or a round "but for its interactive tests". A dev server a session of an earlier version started is not recorded, so the user stops it.
- [ ] `docs/watcher.md`: the script table's rows on the graphs and on `flow-walker.sh`, with a row for the new graph.
- [ ] `docs/flow-graph-walker.md`: a new section dated 2026-12-29, `### A user-review round's interactive tests typed in a terminal`, in the form of the section on a task run's tests. The decisions with reason and cost: one loop under a scope; the ledger's commit as the boundary of a round's own test rounds; an answer bound to its round; the fixes left to the session; the entry on three rounds derived at the end; the changed digest, which asks a round under way once. Then what it supersedes, what stays, what is not yet run, and its suites. Older sections keep their text.

**Verification:**

- Every command a user is meant to type stands in a fenced block of its own.
- `grep -nE "but for its interactive tests|\bR4\b" docs/cli.md docs/watcher.md` shows no sentence that contradicts the new one.

**Deviations from plan:**

- `docs/watcher.md` changed beyond the rows on the graphs and `flow-walker.sh`: the `commit-on-branch.sh` row, the paragraph **Where it runs, by execution mode.** and the headless round's step on its closing observations also gave the tests, or the notes on them, to the session. The new graph is the engine's fourth row, so the later rows' ordinals moved up by one.
- `docs/cli.md`'s paragraph on the two script families also said that a task run is driven "whole but for the interactive tests", which was out of date since the task run's own tests moved. Corrected in the same sentence as the round's.
- The new section of `docs/flow-graph-walker.md` records three decisions the plan does not list: the record of what the user is told at the end, that a mark of `R4` counts once committed, and that there is no fallback.
