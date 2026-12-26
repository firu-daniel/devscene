### 2. Say in the `devscene-run-reports` docstring that no flow's session calls it

**Site:** `devscene-flow-host/src/devscene_flow_host/commands/run_reports.py`, module docstring, three passages:

- the opening — "which the session of a flow typed in a terminal calls to record an agent's report"
- "Committing the record: the calling session commits through `--artifact run-reports`."
- "Two writers of the reports record at once: a session runs `report` while no drive runs."

**Problem.** This branch removed the only instruction that had a session call the command (`plugin/instructions/run_reports.md` and the step in `plan_orchestration_instructions_autonomous.md` → `## Override L`). It updated the two other descriptions of the command: `devscene-flow-host/README.md` ("which no flow's session runs, since the flow host records the reports itself") and the header of `cli/templates/scripts/run-summary.sh` ("No flow's session calls it"). The command's own docstring still names a session as its caller, so it contradicts both. The docstring is where this layer states a module's rule (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).

**Fix.** In that docstring:

- [ ] Replace the opening sentence with: "The `devscene-run-reports` command, which records an agent's report from its return file. No flow's session calls it: the flow host records the agents' reports itself (`host/node_sessions.py`)."
- [ ] Replace the first quoted bullet of *"Deliberately not covered"* with: "- Committing the record: the caller commits through `--artifact run-reports`."
- [ ] Replace the second with: "- Two writers of the reports record at once: the caller runs `report` while no drive runs."

Wrap the lines at the file's width. No behaviour changes, so no new test is needed.
