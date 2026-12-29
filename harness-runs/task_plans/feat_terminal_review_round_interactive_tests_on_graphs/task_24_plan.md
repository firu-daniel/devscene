### Task 24 — Say in the flow documents who runs a round's tests

**Goal:** The plugin's flow documents say that the flow host runs the interactive tests of a user-review round typed in a terminal, over `flows/user_review_interactive_tests.graph.json`, and that the fixes of a failed test round still follow the session's instructions.

**Depends on:** Tasks 21 to 23, whose wording these documents point at.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`
- `plugin/scripts/README.md`
- `plugin/scripts/find-free-port.sh` and `plugin/scripts/poll-dev-server.sh` (header comments)

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`: the wiring table's rows on the review entry point, the session's part, the fixes core with its forks, the terminal walk and the session's notes; the ordered walk with its paragraph on Phase E; and the passages on questions, pausing, the self-pause, heartbeats, observations, dispatch additions and the global kill switch. Each says "outside its interactive tests" or the like of a round today. It becomes "outside the fixes of a failed round of its interactive tests". Find them with `grep -n "interactive test" plugin/docs/AUTONOMOUS_FLOW.md`.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: the passages on who orchestrates a typed flow and on how it asks, the same way.
- [ ] `plugin/scripts/README.md` and the two headers: the flow host runs both scripts in a task run and in a user-review round started from a terminal.
- [ ] What a headless run, the supervised and the semi-autonomous flows do keeps its text.

**Verification:**

- No sentence of the two documents has a round's session start a server, choose a test or tick `R4`.
- The two scripts differ from before in comment lines only.
