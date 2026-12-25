### Task 19 — Document how a typed run implements its plan

**Goal:** The documentation says how the implementation of a task run typed in a terminal runs, what happens to the user's own changes, which part of the run still follows the session's instructions, and why it was built this way.

**Depends on:** every earlier task. **What to describe:** the same command and the same calls go on past the committed plan. The flow host picks each task, builds the implementer's prompt, reads its return, commits, pushes and ticks, and ticks `A` at the end. Then the session goes on with the reviews and all that follows, from its instructions, and gets no end-of-run checks. A task's commit leaves out what was uncommitted when its implementer went out. A file that holds changes of both is asked about once. What an interrupted task changed is put back, with copies under `<stateDir>/scratch/set-aside-<branch>/`, and the task is done again.

### Targets

- `docs/cli.md`
- `docs/watcher.md`
- `docs/flow-graph-walker.md`

**Work:**

- [ ] `docs/cli.md` §5, **A task run typed in a terminal.**: the run's two parts, now split at the implemented plan; what is asked, with a blocker, a workflow change to make and push by hand, and a commit or push that failed or was held; **After the committed plan.** becomes the item on what follows the last task. The line that explains *Both*, and the two-families paragraph, say what the walker drives.
- [ ] `docs/cli.md`, **Your own changes.** and **Changing routes.**: the rules above, and every case in which the run cannot tell the user's edit from its own, each with what happens to it: an edit made while an implementer is at work goes into that task's commit; one made after a session ended with an implementer out, after a call was killed between a task's pick and its hand-out, or before a session takes over from a headless run that stopped inside a task, is put back with a copy kept; a tick set by hand in the story index is taken back; and the two cases of a headless run that takes over in a run copy, which **Changing routes.** states apart, keeping its advice to commit your own changes before you change routes:
  - The session did not end at an answered question of one of the loop's own steps: every file outside `<stateDir>` is put back to the last commit, new ones are removed, no copy is kept, and the next task's commit takes every change under `<stateDir>`.
  - The session ended after such a question was answered and before the run went on from it, for example one about a refused pick, a failed commit or a held push: nothing is put back, and the next task's commit takes every uncommitted file in the repository, the user's included. An implementer's blocker is not such a question. The code is `host/loop_run.py` → `run_entry_loop`, whose `keep_walk` makes `host/drive_start.py` → `prepare_drive` skip the restore.
- [ ] `docs/watcher.md`: the script-table rows of `commit-on-branch.sh` (`--leave-out`), `flow-walker.sh` and `flows/task_implementation.graph.json`, and the sentence on typed runs in **Where it runs, by execution mode.**
- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A task run's implementation typed in a terminal`, after the one on its start and planning. Each decision with its reason and its cost: the user's files are left out and not asked about; the record of a hand-out; shared files asked about once; an interrupted task put back with a copy; the walk's stamp in place of its digest; an answer about a commit that found no work also reaches its task, which a headless run does not do; the reviews stay the session's.
- [ ] The same section: which statements of older entries it supersedes, the planning entry's *"From implementation on"* paragraph among them, and what no real session has shown yet, with the suites under `devscene-flow-host/tests/` and `cli/test/` that hold it until then.

**Deviations from plan:**

- `docs/watcher.md` had no script-table row for `flows/task_implementation.graph.json`, so one was added after the row of `flows/task_setup.graph.json`.
- The plan says a commit or push that failed is asked about; `docs/cli.md` also says that answering repeats that step alone, because the graph's `commit` and `push` nodes resume at themselves. It also states that STOP, the kill switch and an overload leave the task uncommitted, which the plan does not list.

**Verification:**

- Every command an operator types stands in a fenced block, one command per line.
- Each path and symbol the new section names exists, and no older decision's text is rewritten.
- The cases listed in `docs/cli.md` are those the docstring of `host/task_files.py` lists under *"What cannot be told apart"*, with the hand-set tick and both cases of the headless takeover added: the one that puts files back, and the one that goes on from an answered question and commits them.
