### Task 18 — Say in the plugin's flow documents who runs a typed run's gates

**Goal:** The two flow documents under `plugin/docs/` say that the flow host runs the gates of a typed task run, and that the interactive tests before them and the closing steps after them are the session's.

**Depends on:** Tasks 16 and 17. The facts: the session hands over to the flow host twice, at the start and once the interactive tests are done. The flow host runs each gate round, has the test fix plan written and reviewed, has each finding fixed, commits, pushes and ticks `G`. It asks through the session. In a user-review round started from a terminal, the session still runs the gates itself.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the wiring table: the rows on the session's part, the implementation forks, the Run gates phase and the walk through `flow-walker.sh run`.
- [ ] `AUTONOMOUS_FLOW.md`, the ordered walk and the sections after it: who takes the steps in **4. The interactive-test phase** and **5. The Run gates phase**, and every sentence that ends the flow host's part of a typed task run at the last review's fixes, those on questions, pauses, the kill switch and the dispatch additions among them.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same change wherever it says who drives a typed task run.

**Verification:**

- `git grep -nE "(typed|started) (in|from) a terminal" -- plugin/docs` finds no sentence that gives a typed task run's session a gate, a test fix plan or a test fix.
- What the two documents say of headless runs, docs catalog runs and user-review rounds is unchanged.
- The tree guards these files select pass, each run through the single-file command.
