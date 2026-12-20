### Task 23 — Document the driven fixes in the developer documents

**Goal:** Record the decisions behind the driven fixes, and update every developer document that says where a round's engine session takes over.

**Depends on:** Tasks 1 to 22. Check each statement against the code they landed.

The decisions to record, each with its reason:

- **The fixes have a graph of their own**, the task loop's plus a review and a limit step. A shared graph would change the digest a task run recorded and park that run.
- **The limit is counted from review files that are not committed**, above the number the last answered limit question names. The walk's counter starts at 0 on every drive, and a later round writes to the same folder.
- **A limit question names the fix, its round, the layer and the latest file.** The next drive reads the count's start from it, and an answer is matched by fix and round.
- **An interrupted fix is undone and run again whole**, and finished work is read from `HEAD` only. A tick on disk may belong to a commit that never landed. Cost: while a fix is unfinished, a person's uncommitted edit is dropped with it, and the question says to commit such an edit first.
- **Without an interrupted fix nothing is restored**, so a person's untracked files stay.
- **The plan states a Should Fix's commit type**, because a program cannot judge it from prose. A plan without the line commits as `chore`.
- **`layer-reviewer` judges recorded assumptions**, since a round has no branch review.
- **`R3` keeps its own commit**, because the Done summary reads the history back to it.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: after `### A user-review round's fix planning`, add `### A user-review round's fixes`, dated and naming this branch, with the decisions above. Then say what it supersedes in the section before it: the hand-off at `R3`, that the engine session starts at implementing the fixes, and what the tree check leaves out. Close with **Not yet run.**: what a real run must still show, and which suites hold the behaviour with the agents stubbed. The older record stays as written.
- [ ] `watcher.md`: the shipped-files table names the new graph. The script-driven planning section adds the fixes to what the driver does in a round, gives the new hand-off and launch text, and the new wording `round start, fix planning and fixes` in the overload message.
- [ ] `remote-execution.md`: in the script-driven planning section, the driver also implements the fixes, stops before a fix that does not fit the job's remaining time, and the next job goes on at that fix. In the two lists of what the bundle carries, add `user_review_fix_plan_point_reviews/<branch>_fix_plan/`, and say why.
- [ ] `instruction-files.md`: update its text on a driven round, and its lists of which files cite a shared module where Tasks 2 and 19 added a citation.

**Verification:**

- Re-run the story index's derivation entry A. Every file it prints is a row of the register, and none still says that a driven round's engine session implements the fixes, except inside a dated record that a later one supersedes.
- The new section gives no measured time and no count of tests.

**Deviations from plan:**

- `instruction-files.md`: no citer list changed. Tasks 2 and 19 added no pointer to a module `## 1. Who cites each shared module` lists: their new citations name `layer-reviewer.md` and `branch-start-user-review-fix-autonomous.md`. The text on a driven round went into `### The fixes loop`.
- `flow-graph-walker.md`: the new section also supersedes the Phase A record's statement that an assumption is judged once, at branch level, which Task 2 made false.
