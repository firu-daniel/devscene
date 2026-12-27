### Task 23 — Record the decisions and update the watcher reference

**Goal:** The documents of record say why a typed round's fixes were built this way, what that cost, which older entries it supersedes, and what no real session has shown yet.

**Depends on:** every earlier task.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A user-review round's fixes typed in a terminal`, after the one on its start and planning. Each decision with its reason and its cost:
  - the walk goes on to `R3` in the call that commits the plan;
  - whose a file is follows the task run's rules, and a fix is named with its round;
  - an interrupted fix is put back with a copy, but its review files stay and count;
  - the fix row follows the ledger's round, so a newer review file waits;
  - an edited input file has the open fix done again;
  - once `R3` is resolved, a typed run asks about nothing a later step left;
  - an answer raised at a push reaches no fix.
- [ ] The same section: which statements of older entries it supersedes, by heading, among them, in the section on the round's start and planning, that the walk stops after the fix-planning row, that a headless run's interrupted fix is asked about, that a newer review file takes the round over at any time, and that such a round follows the session from the fixes on. Then that no graph file changed, so the description of `user_review_fixes.graph.json` still names the run driver as its only reader, and **Not yet run.**, with what a real session still has to show and the suites that hold it until then.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh` and `flows/user_review_fixes.graph.json`, whose reader is now also `flow-walker.sh run` and `returned`, and **Where it runs, by execution mode.**

**Verification:**

- No older decision's text is rewritten: the new section says what changed.
- Each path, symbol, suite and heading the new text names exists.
- No figure is given for time or cost: none was measured.

**Deviations from plan:**

- The plan says that the description of `user_review_fixes.graph.json` still names the run driver as its only reader. It names no reader. The section says so, and that the sentence is still in the descriptions of `user_review_setup.graph.json` and `user_review_fix_planning.graph.json`.
- `docs/watcher.md`: the row of `commit-on-branch.sh` changed too. It said that the flow host commits in such a round only up to the fix plan and only through `--artifact`.
- That an answer given while a newer review file is on disk starts the newer round rests on reading `host/engine_run.py` and on Task 22's note, not on a test. The section says so.
