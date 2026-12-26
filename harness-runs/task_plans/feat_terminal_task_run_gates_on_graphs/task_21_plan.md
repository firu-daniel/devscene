### Task 21 — Document how a typed run takes its gates

**Goal:** The documentation says how the gates of a task run typed in a terminal run, what a gate result covers while the user has uncommitted changes, which parts of the run still follow the session's instructions, and why it was built this way.

**Depends on:** every earlier task. **What to describe:** after the last review the flow host stops at the interactive tests when they are on, the session runs them, and the flow host goes on with the gates. It starts each round, unsandboxed, once. A round may outlast a call; the session waits by calling again. A failed round gets a plan, written and reviewed by agents, and each finding its own fix and commit, for five rounds at most. Then the session does the documentation phase and the closing steps from its instructions, with no end-of-run checks.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/cli.md` §5, **A task run typed in a terminal.**: the run's parts; what is asked during the gates and where each answer goes; **After the reviews.** becomes the items on the interactive tests, the gates and what follows them. The line that explains *Both*, the sentence on what STOP and PAUSE do, now also while a round runs, and the two-families paragraph say how far the walker drives.
- [ ] `docs/cli.md`, a new item on what a gate result covers: the gates read the files on disk, so a pass or a fail covers the user's uncommitted changes too, while the branch holds only what is committed. A round is run again after an answer when a file outside `<stateDir>` changed since it started. The advice is to commit or put away such changes before the gates start.
- [ ] `docs/cli.md`, **Your own changes.**, **When the run cannot tell your edit from its own.** and **Changing routes.**: the rules for a test fix plan's files and for a test fix, each case that cannot be told apart with what happens to the edit, and a headless takeover while a round runs, a plan is written or a fix is made.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh`, `run-test-suite.sh` and `task_run_gates.graph.json`, and every sentence that ends a typed task run's drive at the last review.
- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's gates typed in a terminal`, after the one on its reviews. Each decision with its reason and its cost: the hand-over at `E`; no launcher; a call that ends while the round runs; the verdict that stands over uncommitted files; the plan's own files asked about every time; both routes taking back a test fix's tick. Then which older statements it supersedes, those of the reviews' entry on what stays the session's among them, and what no real session has shown yet, with the suites that hold it until then.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each path and symbol the new section names exists, and no older decision's text is rewritten.
- The cases `docs/cli.md` lists are those the docstring of `host/task_files.py` lists under *"What cannot be told apart"*, with the hand-set tick and each case of a headless takeover added.

**Deviations from plan:**

- `docs/watcher.md` had no script-table row for `task_run_gates.graph.json`, so one is added after the four review graphs' row. The `commit-on-branch.sh` row changed too, since it ended a typed task run's commits at the last review.
- `docs/cli.md` §6, **What a host needs.**, changed too: it said that an autonomous flow started from a terminal runs its gates from its own session, which now holds for a user-review round alone.
- `docs/cli.md` also says that a tick set by hand at `G` stays, so the gates are taken as passed. The plan's cases do not name it; it follows from the rule for `G` in `host/engine_run.py`.
- What `docs/cli.md` says of a headless run that takes over a user's uncommitted files during the gates rests on reading `host/run_gates_run.py` and the stage set in `commit-on-branch.sh`: `test_terminal_gates_interruptions.py` leaves that case out by its own header.
