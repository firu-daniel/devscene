### Task 11 — Register the guard's new files and record the decisions

**Goal:** The park-point corpus test runs on a change to each file it reads, and the maintainers' documents say how a planned workflow change is asked for and what the run summary's figures rest on.

**Depends on:**

- **Task 2**: `host/loop_exits.py` writes a workflow park point's question itself: the change word for word, where to commit it, to push it, and to answer only then.
- **Task 3**: the summary's step pushes the commits still waiting before it writes the section, and a push that does not land changes nothing.
- **Task 5**: a manual step opening `Workflow change (Task <K>): ` is left out once that task is ticked with no disposition and its workflow files are on the remote.
- **Task 6**: `fixed` counts the `QA finding` commits with neither a disposition nor an index-only record, and a task run's dispositioned units include the test findings closed without a fix.
- **Task 7**: a blocked test's cause comes from the committed merged index of a failed test round, else from the committed improvement observations.
- **Task 9**: `cli/test/workflow-park-point-corpus.test.mjs` now also reads `plugin/commands/branch-answer.md` and `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md`.

### Targets

- `devscene.config.json`
- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`

**Work:**

- [ ] `devscene.config.json` → `treeGuards`: two entries for `test/workflow-park-point-corpus.test.mjs`, one covering each file Task 9 names, beside that test's existing entries.
- [ ] `docs/flow-graph-walker.md`, after the bullet **A park point whose change is on `HEAD` closes on `park_point_landed`**: one bullet, in that section's form of decision, reason and cost. The flow host writes the workflow park point's question from the task's own file, on every loop row and every route. Cost: a change the user commits in another checkout is not seen by a local run, whose working copy is not moved forward when it resumes.
- [ ] The same document, at the end of the decisions under `### A user-review round's section of the run summary`: one dated paragraph for both kinds of section, giving the decisions of Tasks 3, 5, 6 and 7 with their reasons, and two costs. A plan written before the fixed opening keeps its workflow step listed. A push that fails before the section and lands right after it leaves the commits listed as unpushed.
- [ ] `docs/watcher.md` → **A change to a workflow file parks a local run.**: say that this is about commits already made, and that a change the plan leaves to the user parks earlier, at its own step, in a local run and in a job alike, with a question that shows the change and says to commit and push it before answering.
- [ ] `docs/remote-execution.md` → `## 11. Security`, workflow edits: where it says that the question states where to make the commit, cite `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py` in place of `plugin/instructions/task_plan_writing_instructions_autonomous.md` → `## The session's part`.

**Verification:**

- `node schemas/validate.mjs validate -s schemas/devscene.config.schema.json -d devscene.config.json` reports the file as valid.
- Every path and symbol the new passages cite exists: check each with `git grep`.
- No new passage names a location on this machine or cites a line number.
