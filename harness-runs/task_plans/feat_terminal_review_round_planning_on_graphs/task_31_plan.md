### Task 31 — Record the decisions and update the watcher reference

**Goal:** The documents of record say why a typed round's planning was built this way, what it cost, which older entries it supersedes and what no real session has shown yet.

**Depends on:** every earlier task.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/converging-plan-reviews.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new dated section, `### A user-review round's start and planning typed in a terminal`, after the task run's closing steps. Each decision with its reason and its cost: the walk stops after the fix-planning row while the engine's whole table is hashed and its older walks discarded; the files a writer's restore would put back are asked about first, and that question is raised by a commit node so that its answer never reaches the writer; a headless run that stopped with everything committed leaves the user's edits theirs; a screened file is checked before every prompt and before the last commit; a newer review file takes the round over; the interrupted fix of a headless run is asked about; the observations wait outside the checkout for the session's own step, which one call hands them to.
- [ ] The same section: which statements of older entries it supersedes, by heading, for a typed user-review round up to its committed fix plan; that the two graphs' descriptions still name the run driver as their only reader, because an edit would change the digest every running round has recorded; and **Not yet run.**, with what a real session still has to show and the suites that hold it until then.
- [ ] `docs/watcher.md`: the script-table rows of `flow-walker.sh`, `prompt-injection-screen.sh`, `commit-on-branch.sh`, `flows/user_review_setup.graph.json` and `flows/user_review_fix_planning.graph.json`, and **Where it runs, by execution mode.**
- [ ] `docs/converging-plan-reviews.md`: the decision on a resumed fix-plan session gets a dated **Changed** note: a typed round is resumed as a headless one, and only the missing gates go out again. Its citations of the removed `## Override 2` stand as the record of that time, said once in the note. The debt entry in section 2 no longer names an autonomous flow typed in a terminal.

**Verification:**

- No older decision's text is rewritten: the new section and the dated note say what changed.
- Each path, symbol, suite and heading the new text names exists.
- No figure is given for time or cost: none was measured.

**Deviations from plan:**

- The plan says that on a resumed round only the missing gates go out again. That is true of a gate whose return the flow host has taken. When a session ends before it hands a set's returns back, every gate of the set goes out again, the one that had answered too (`devscene-flow-host/tests/test_terminal_round_interruptions.py` → `test_a_round_one_gate_of_which_had_answered_closes_once`). The dated note says so.
