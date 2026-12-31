Origin: Phase G test-fix-plan-writer
Test fix plan: <index_path>

Round <gate_round>'s test fix plan holds no fix: its `## Not fixable on this branch` section names each failure and why it is not this branch's to fix.

## Q1 — How should Phase G continue past round <gate_round>?

- Authorise fixing named failures on this branch, naming each one: the writer moves each named failure into the readiness list.
- The cause was cleared outside the branch — the environment or a tool changed — so no code changes: the writer returns `fixable` `0`, and the next round's gates run.

Stopping the run is not an answer: a park left unanswered runs nothing, and a run is stopped through `<state_dir>/STOP` or the kill switch.
Going on to Phase D with the gate failing is not a route: `<run_gates_entry>` ticks only on `pass`, and Phase D halts while any entry is `[ ]`.
