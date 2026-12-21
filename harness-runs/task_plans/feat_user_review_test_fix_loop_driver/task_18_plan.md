### Task 18 — Document the driven test fixes of a round in the developer documents

**Goal:** Make the developer documents say that, with `execution.scriptDrivenPlanning` on, the run driver makes and reviews a round's test fixes and runs the gate rounds after them, locally and in a GitHub job. They must also say where the engine session still takes over, and record the decisions behind it with their reasons.

**Depends on:**

- Task 9: the round's Run gates row makes, reviews and commits the fixes.
- Task 10: an unfinished fix is handed on as `fix_unfinished`.
- Tasks 12 and 13: the suites the record names as holding the behaviour.
- Task 17: the `docs/config.md` row these documents cite.

**Where this layer stops.** Prose in four documents. The record `### A user-review round's Run gates` in `docs/flow-graph-walker.md` is dated and stays as written; the new record follows it and states what it supersedes.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/instruction-files.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new `### A user-review round's test fixes` after `### A user-review round's Run gates`, opening **Decision <date> (`feat_user_review_test_fix_loop_driver`).**, with the date the task runs. One bullet per decision, each with its **Reason:**:
  - the walk runs row `G.4` per round with per-unit review on (`host/fix_loop.py` → `review_gate_fix_row`, `GateFixLoop`), because the task prompt decides it;
  - a fix is named with its gate round and user-review round, because one clarification folder serves every round;
  - the review limit is counted from the review files and reset by an answer (`host/layer_reviews.py`, `host/fix_item_answers.py`), as for the round's fixes;
  - a fix found already passing closes by its commit, as for a task run;
  - an unfinished fix is told from `HEAD` and the open-fix record and restored whole (`host/open_review_gates.py` → `unfinished_gate_fix`, `host/review_gate_fixes.py` → `start_round_fixes`), with the cost that a person's uncommitted edit while a fix is open is dropped with it;
  - the only hand-off at `RG` left is `in-session`.
  
  Then **This supersedes** for the earlier record's first bullet and its `SESSION_FIX_LINE` mention, and a **Not yet run.** paragraph naming what a real run must still show and the suites that hold it.
- [ ] `docs/watcher.md`: the `flows/user_review_run_gates.graph.json` row of the shipped files table, and step 5 of `### Script-driven planning (opt-in pilot)`. Each says the driver runs the round's Run gates and its test fixes, implemented, reviewed and committed one by one before the next gate round, and hands off at `RG` only on `in-session`. Cite the new record.
- [ ] `docs/remote-execution.md` → `### Script-driven planning`: "runs the round's Run gates as far as its test fixes" becomes "runs the round's Run gates with their test fixes". Add that, in a job, the driver stops before a test fix that does not fit the remaining time, with every earlier fix committed and pushed, and the next job goes on at that fix, citing the new record.
- [ ] `docs/instruction-files.md` → `### The fixes loop`: the bullet "the run driver runs the round's Phase G up to G.3" says it runs the round's Phase G through G.4. It runs row `G.4` with per-unit review on, `devscene-flow-host/src/devscene_flow_host/host/fix_loop.py` → `review_gate_fix_row` restating that row's cells and the fixes core's `<test_fix_findings_root>`, which `devscene-flow-host/tests/test_review_gates_agreement.py` holds. A change to how a test fix is run is therefore an edit to the core or the unit loop and to both copies of the graph.

**Verification:**

- `git grep -nE "as far as its test fixes|up to G\.3" -- docs/watcher.md docs/remote-execution.md docs/instruction-files.md` finds nothing.
- `grep -n "### A user-review round's test fixes" docs/flow-graph-walker.md` finds the new record once, after `### A user-review round's Run gates`.
- Every symbol the new text cites exists: `git grep -n "def unfinished_gate_fix\|def start_round_fixes\|def review_gate_fix_row\|class GateFixLoop" -- devscene-flow-host/src` finds each.

**Deviations from plan:**

- The new record carries one bullet more than the six the plan lists: **PAUSE and the job's time check wait for a fix's commit** (`host/fix_loop.py` → `GateFixBoundary`). Without it, the `docs/remote-execution.md` sentence the plan asks for would cite a record that does not state the behaviour.
- `docs/watcher.md`: besides the table row and step 5, step 6 (the engine session no longer enters `RG` on open test fixes), step 1 (the tree check leaves out every file when a test fix was interrupted, `host/engine_run.py` → `_left_by_an_earlier_drive`) and the closing citation list (adds the new record) were edited, because each contradicted the new step 5 or left out the new record.
- **Assumption:** step 5 of `docs/watcher.md` names a test fix layer's fifth failed review as a park, says an answer about a test fix reaches that fix of that gate round and round alone, and says to commit your own edit before resuming an interrupted test fix. This mirrors step 3's wording for the round's fixes, and it is reversible as a prose edit.
