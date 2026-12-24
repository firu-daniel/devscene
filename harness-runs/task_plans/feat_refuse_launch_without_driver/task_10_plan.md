### Task 10 — Correct the flow host README

**Goal:** the flow host's README no longer says that an engine session runs a headless launch whose driver could not start.

**Depends on:** Task 7. The behaviour to describe: such a launch starts no agent session and is recorded `failed`, naming the cause and the remedy, and `/devscene:branch-resume` starts a local run again once the cause is fixed (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_ready`, `spawn_engine`).

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] Rewrite these sentences:
  - the one under `devscene-run-driver`, *"An engine session runs only on a launch whose driver could not start"*, to what the watcher now does;
  - *"A round an engine session finishes, because the driver could not start, gets no end-of-run checks"*: remove it, or keep it for a round finished from a terminal if the README needs that case;
  - the graph-hash bullet, *"such as one an engine session wrote because the driver could not start"*: the gate still records the line on a ledger that has none, so give a cause that can still happen, or none.
- [ ] Leave the sentences that say what the code does with an engine session's records: whose park a row ignores, who runs `devscene-run-reports`. That code stays.

**Verification:**

- `git grep -nE 'driver could not start|driver can start' -- devscene-flow-host/README.md` shows no sentence that sends a run to an engine session.
- No file under `devscene-flow-host/src/` or `devscene-flow-host/tests/` changed.
