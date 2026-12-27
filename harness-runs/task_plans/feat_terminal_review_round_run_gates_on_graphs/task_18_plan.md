### Task 18 — Say in the plugin's flow documents who runs a typed round's gates

**Goal:** The two flow documents say that the flow host runs the gates of a user-review round started from a terminal, and which parts of that round the session still orchestrates.

**Depends on:** Tasks 15 to 17. The facts:

- In a round started from a terminal the flow host walks the first five of the round's graphs, up to the tick of `RG`. It hands over at `R4` for the interactive tests, and the session issues the first command again after them.
- It runs each gate round without a sandbox and without the launcher, has the test fix plan written and reviewed, has each test fix implemented, reviewed and committed, pushes and ticks. The session starts the agents it is told to start, puts the questions to the user and, when a gate round outlasts a call, issues the next command printed.
- From the first open entry after `RG` the session orchestrates the documentation phase and the closing steps, and the round gets no end-of-run checks.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`, the tables: the round's entry point, the Run gates phase, the session's part of a round, the fixes core and its forks, the terminal walk and the observations module.
- [ ] `AUTONOMOUS_FLOW.md`, the prose: which fork covers what, who orchestrates which part, the Run gates phase, and the passages on questions, PAUSE, the self-pause, the heartbeat and progress lines, the observations and the dispatch additions, each of which ends the flow host's part at the updated UI-test plan today.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: who the engine is in which part of a round, and which questions have a file.

**Verification:**

- `git grep -nE "updated UI-test plan|after .?RU|the session runs the phase itself" -- plugin/docs`: every hit agrees with the facts above. What the documents say of the documentation phase and the closing steps of a round stays.
- What they say of headless rounds, of task runs and of the semi-autonomous flow is unchanged.
