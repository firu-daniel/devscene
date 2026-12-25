### Task 20 — Say in the plugin's flow documents how a typed task run runs

**Goal:** `plugin/docs/` says that a task run typed in a terminal walks the headless run's graphs up to the committed plan, and that its session follows its instructions from implementation on.

**Depends on:** Tasks 16 to 19 for the files it describes.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] The wiring table of `AUTONOMOUS_FLOW.md`: the screen's row (the session runs it only in a user-review round), the planning core's row, the routing row (who walks `flows/task_plan_writing.graph.json` on each route), the planning forks' row (one fork, and the autonomous file as the session's part with the two shared contracts) and the `terminal_walk.md` row, which now serves two flows.
- [ ] **Who takes the steps depends on how the run started**, the question passage, the pause and self-pause passages, the kill-switch bullet and the dispatch-additions passage: each says what a typed task run does before and after its committed plan. Planning questions have a question file and are asked live; the session's own questions later have none.
- [ ] The passage that calls the two contracts the planning fork's: they stay in that file, which is no longer a fork.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the paragraph saying that a flow typed in a terminal has no driver and its session is the orchestrator, and the one on how it asks a question: name the part the flow host takes in a task run and in a docs catalog run.

**Verification:**

- Every heading the two documents cite in `plugin/instructions/` exists after Task 19.
- Neither document still says, without the exception, that the session of a task run screens the prompt, keeps the ledger or commits the plan.
- Both keep their `**Who reads this:**` statement, and neither restates a step the instruction files own.
