### Task 20 — Record the decisions and update the watcher reference

**Goal:** The documents of record say why a typed round's UI-test plan update was built this way, what that cost, which older entries it supersedes, and what no real session has shown yet.

**Depends on:** every earlier task.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A user-review round's UI-test plan update typed in a terminal`, after the one on its fixes. Each decision with its reason and its cost:
  - the walk goes on to `RU` in the call that commits the last fix;
  - the record of the started update says whose a plan file is, and a file of the user's is asked about before the writer goes out;
  - what a cut writer left is put back with a copy, where a headless run keeps none;
  - the question about the user's files is raised by the commit's node, so its answer reaches no writer;
  - an update under way is finished for the ledger's round before a newer review file starts its own, also in the `run` after an answered question. The fixes differ: there such a `run` starts the newer round. The reason: the older round's fixes are committed, and no later step would update the plan for them. A headless drive still goes by the active round;
  - an input edited while the writer is out is screened after the update is committed, and the update is not made again.
- [ ] The same section: which statements of older entries it supersedes, by heading, among them, in `### A user-review round's fixes typed in a terminal`, that the walk ends at `R3`, that `next:` names `RU`, that the update is the session's, and that a typed run asks about nothing a later step left once `R3` is resolved; and in `### A user-review round's UI-test plan update`, whose a person's edit of the plan is.
- [ ] The same section: no graph file changed, so the description of `user_review_ui_test_plan.graph.json` still says that no session walks it and that the run driver is its only reader. Then **Not yet run.**, with what a real session still has to show and the suites that hold it until then.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh`, `commit-on-branch.sh` and `flows/user_review_ui_test_plan.graph.json`, whose reader is now also `flow-walker.sh run` and `returned`, and **Where it runs, by execution mode.**

**Verification:**

- No older decision's text is rewritten: the new section says what changed.
- Each path, symbol, suite and heading the new text names exists.
- No figure is given for time or cost: none was measured.
