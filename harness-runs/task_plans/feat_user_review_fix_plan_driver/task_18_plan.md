### Task 18 — Document driven fix planning in the developer documents

**Goal:** Record the decisions behind driven fix planning with their reasons, and correct every developer document that says the engine session plans a driven round's fixes.

**Depends on:** Tasks 1 to 17, which this describes. The facts:

- The graph is `user_review_fix_planning.graph.json`; its row owns `R1` and `R2` and narrates `[fixplan-drive] `. On a new round the driver hands off at `R3`, and the session goes to its command's step 7.
- The lessons, then the draft, are committed and pushed before any review. `R1` is ticked by the passing round's commit, `R2` by the fix plan's.
- Every park names its plan on a `Fix plan: <index path>` line. Only answers to such a park reach the writer, and `fix_plan_<N>_answers.md` records which were applied and from which round the limit counts.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/converging-plan-reviews.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `flow-graph-walker.md`: after `### The start of a user-review round`, add `### A user-review round's fix planning`, a dated record in the same form: each decision with its reason. Cover the graph of its own, the draft committed before its review, the limit counted from a committed record, the answers matched by plan, the paths the working-tree check leaves out after an interrupted drive, stops only before an agent starts, the older round's walk dropped, and no restore of the run copy. Say which bullets of the record above it supersedes, and leave that record as written. End with what no real run has shown yet, and the suites that hold it.
- [ ] `watcher.md`: add the graph to the shipped-files table. In **The sequence for a user-review round.**, add the fix planning as its own step, with its parks, and have the engine session continue at `R3` and step 7. Correct the files a round's launch needs, and the overload wording.
- [ ] `remote-execution.md`: in the script-driven planning section, a job's driver also plans the round's fixes, stops before an agent that does not fit the job's remaining time, and the next job continues from the commits. Name the new walk file where the bundle's walker state lists which walks it holds.
- [ ] `converging-plan-reviews.md`: the fix-plan loop now has a graph on the script-driven path, so a resumed round there starts only the missing reviews, and its limit survives a lost walk. Keep both decisions as they stand for an engine session that plans the fixes, and narrow the debt under `## 2. Known tech debt` to that path.
- [ ] `instruction-files.md`: list the graph and its `scripts/flows/` copy, and the flow host's agreement test, among what cites the fix-plan core, naming `## Dispatch blocks` and its three headings. Add to the fix-plan loop's authoring notes that the driver cuts those blocks by heading and count, and reads the limit and the folders from the core's text, so an edit to either is an edit to the graph.

**Verification:**

- Re-run the story index's derivation entries A to D. Every hit that says where the engine session takes over now says implementing the fixes, or is a dated record marked as superseded.
- Every file, heading and test the new text names exists.
- The tree guards `devscene.config.json` → `treeGuards` selects for `docs/instruction-files.md` and `**/*.md` pass.

**Deviations from plan:**

- The plan has `docs/instruction-files.md` say that the driver reads the limit and the folders from the core's text. It does not: it goes by the graph, and `devscene-flow-host/tests/test_core_agreement.py` compares the graph with the core's text. The note says that, and keeps the plan's conclusion that an edit to either is an edit to the graph.
- `docs/instruction-files.md` had no citer list for the fix-plan core, so one was added, for `## Dispatch blocks` and its three headings. It also lists `devscene-flow-host/tests/test_fix_plan_dispatch.py`, which names two of those headings.
