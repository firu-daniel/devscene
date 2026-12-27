### Task 20 — Say in the plugin's flow documents who runs a round's docs phase

**Goal:** The two flow documents say that the flow host drives a typed round through its documentation phase, and the commit module nothing uses any more is gone.

**Depends on:** Tasks 15, 16, 17 and 19. Task 15 took the pointers to `commit_calls.md` out of `dispatch_discipline_instructions.md` and `improvement_observations_instructions.md`, and Task 19 the one in `docs_phase_instructions.md`. The facts:

- In a round typed in a terminal the flow host walks the first six graphs of a headless round, up to the tick of `R5d`, but for the interactive tests at `R4`. The session runs the closing steps from the first open entry after `R5d`.
- The session starts the docs agents and puts the questions to the user, a phase found off among them, with the outcomes of a headless round.
- `docs_phase_instructions.md` is only the source of the docs agents' prompts, on every route.
- No agent issues a commit whose subject it writes itself.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`
- `plugin/instructions/commit_calls.md` (deleted)

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the opening paragraphs and `## The wiring table`: the rows on the routing, the hands-on-review entry point, the session's part, the fix-implementation core, `terminal_walk.md`, the docs phase, which no `Override H` activates now, and the observations. The row on `commit_calls.md` goes.
- [ ] The same file, the prose: `## The inner loop of a task-prompt run`, its step 6 above all, and each later section that says a round's flow host part ends at the passed gates or that its session runs the docs phase, the parks, the pause, the heartbeat lines, the observations and the dispatch additions among them.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the same facts where it says who orchestrates a round and who writes its question files.
- [ ] Delete `plugin/instructions/commit_calls.md` once `git grep -n "commit_calls" -- plugin` shows no other file that points to it.

**Verification:**

- `git grep -nE "passed gates|after .?RG|Override H|commit_calls|session runs the phase itself" -- plugin`: no hit but those that speak of the gates themselves.
- `### ` and `## ` headings of both documents are unchanged.
- The two documents state only the flow. They restate no rule of the files they point to.

**Deviations from plan:**

- `AUTONOMOUS_FLOW_WHITEBOARD.md` also publishes the number of files in `plugin/instructions/`, which the deletion changes. The published number was already one or more behind, so it was set from `ls plugin/instructions/*.md | wc -l` (39 before the deletion, `README.md` included): thirty-seven instruction files, thirty-eight `.md` files.
