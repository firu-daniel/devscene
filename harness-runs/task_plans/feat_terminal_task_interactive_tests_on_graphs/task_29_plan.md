### Task 29 — Say in the flow documents who runs the tests

**Goal:** The plugin's flow documents and its helper-script notes say that the flow host runs a typed task run's interactive tests and that the session makes the fixes of a failed round.

**The facts.** In a task run started from a terminal the flow host starts and stops the dev server, picks each test, builds the tester's prompt, reads the return, commits each pass, commits a failed round's findings as one list and ticks `E`. The session starts each tester as a sub-agent, one at a time. After a failed round it fixes the findings from its instructions and starts the flow host again. In a user-review round started from a terminal the session still orchestrates the tests. A headless run skips them. The flow host calls `find-free-port.sh` and `poll-dev-server.sh`. It never calls `kill-dev-server.sh`, since that script stops whatever listens on the port.

**Depends on:** Tasks 26 to 28.

### Targets

- `plugin/docs/AUTONOMOUS_FLOW.md`
- `plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md`
- `plugin/scripts/README.md`
- `plugin/scripts/find-free-port.sh` and `plugin/scripts/poll-dev-server.sh` (the `# Used by` header lines only)

**Work:**

- [ ] `AUTONOMOUS_FLOW.md`: the walk's opening paragraph, **4. The interactive-test phase** and the wiring-table rows that call the tests the session's in a task run. Keep the round's part and the headless skip.
- [ ] `AUTONOMOUS_FLOW_WHITEBOARD.md`: every sentence that makes the session the orchestrator of a task run's tests, and the one on several terminal sessions testing at once, if it says who starts the server.
- [ ] The two scripts and their README: the flow host as a further caller, by its repo-relative module path `devscene-flow-host/src/devscene_flow_host/host/dev_server.py`.

**Verification:**

- `grep -n -i "interactive" plugin/docs/AUTONOMOUS_FLOW.md plugin/docs/AUTONOMOUS_FLOW_WHITEBOARD.md` shows no sentence that contradicts the facts above.
- The two scripts change in comment lines alone.
