### Task 13 — Drop the pilot wording from the flow host's README

**Goal:** `devscene-flow-host/README.md` no longer calls the run driver a pilot or describes it as off.

**Depends on:** Task 6, which makes every headless launch take the driver when it is ready.

**The facts to write from.** Every headless launch starts with the run driver. An engine session writes a ledger only where the driver could not start, or on a run that began before the driver recorded graph hashes. No Python file changes: what the driver does is not part of this branch.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] The bullet on the ledger's `- graph-hash:` line says the gate still records the line on a ledger that has none, *"such as one an engine session wrote with the pilot off"*. Say: such as one an engine session wrote because the driver could not start.
- [ ] The executor table's `session_args` row says *"the pilot passes it for every node"*. Name the driver instead of the pilot. If the function it cites, `cli/templates/scripts/lib/planning-node-lib.sh` → `pnl_agent_flags`, no longer exists, cite its replacement, `host/agent_flags.py` → `session_args`.
- [ ] Read the passage on `devscene-run-driver` (*"the watcher's first step on a script-driven launch"*) and say *"on every headless launch"*, keeping what it says about a docs catalog run.

**Verification:**

- `git grep -n -i "pilot\|script-driven launch\|scriptDrivenPlanning" -- devscene-flow-host/README.md` prints nothing.
- `git diff --name-only HEAD -- devscene-flow-host` lists the README alone.
