### Task 20 — Document how a typed run reviews its branch

**Goal:** The documentation says how the reviews of a task run typed in a terminal run, what happens to the user's own changes, which part of the run still follows the session's instructions, and why it was built this way.

**Depends on:** every earlier task. **What to describe:** the same command and calls go on past the last task. The flow host has the branch reviewed for parity where that is on, then for architecture, then by the code and the skeptic review, has the last two checked, runs every fix, commits, pushes and ticks, up to `C2f`. Then the session goes on with the interactive tests, the gates and the closing steps from its instructions, and gets no end-of-run checks. A review's commit and a fix's leave out the user's files. Before a reviewer goes out, a change of the user's in that review's index or findings folder is asked about until it is committed or moved away. A file that holds changes of both is asked about once before a commit. What an interrupted reviewer or fix changed is put back, with copies under `<stateDir>/scratch/set-aside-<branch>/`, and that step is done again whole.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`
- `docs/structured-agent-returns.md`

**Work:**

- [ ] `docs/cli.md` §5, **A task run typed in a terminal.**: the run's two parts, now split where the last review's fixes are committed; what is asked, with a reviewer's question, a review that did not pass its check within the limit and your own change in a review's files; **After the last task.** becomes the item on what follows the reviews. The line that explains *Both*, the sentence on what PAUSE, STOP and an overload do, and the two-families paragraph say how far the walker drives.
- [ ] `docs/cli.md`, **Your own changes.**, **When the run cannot tell your edit from its own.** and **Changing routes.**: the rules above for the reviews, and every case in which the two edits cannot be told apart, for a reviewer as for an implementer, each with what happens to it. In **Changing routes.**, a headless run that takes over during the reviews also returns the review's index and findings folder to the last commit, with no copy, and commits what is in the meta-review folder; its two cases during the implementation hold for a fix.
- [ ] `docs/watcher.md`: the script-table rows of `commit-on-branch.sh` (`--leave-out` for a review's commits), `flow-walker.sh`, the four review graphs where the table lists graphs, and `run-summary.sh`, whose `report` verb no session calls and whose citation of the removed `plugin/instructions/run_reports.md` goes. `docs/structured-agent-returns.md`: one dated sentence after the entry of 2026-12-15, that the instruction it cites was removed and that the flow host records these reports on every route.
- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's reviews typed in a terminal`, after the one on its implementation. Each decision with its reason and its cost: the four rows are driven and the interactive tests stay the session's; the user's files in a review are asked about before the reviewer goes out, every time; the meta-review files of an interrupted review stay; an edited task prompt starts a review over; questions captured in a call that could not commit or push them are asked of the reviewer again, as in a headless run; both routes take back a tick no commit holds, a tick set by hand included, but never a `[-]`.
- [ ] The same section: which statements of older entries it supersedes, those in the implementation entry on `moved_the_walk_last` and *"any other headless drive reads the index as it is on disk"* among them, and what no real session has shown yet, with the suites that hold it until then.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each path and symbol the new section names exists, and no older decision's text is rewritten.
- The cases `docs/cli.md` lists are those the docstring of `host/task_files.py` lists under *"What cannot be told apart"*, with the hand-set tick and each case of a headless takeover added.
- `git grep -n "run_reports\.md" -- docs/watcher.md` prints nothing.
