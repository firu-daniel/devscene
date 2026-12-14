### Task 10 — Count refused calls per agent, record reported staleness, and drop "planning" from session headings

**Goal:** Replace one entry per session with refused calls by one entry per drive, keep what the plan writer reports about the conventions documents, and stop calling every phase's session a planning session.

**Depends on:** Task 8, `Observations.put(key, category, problem, evidence, cost)`, which adds or replaces this drive's entry for a key, and `add(…)`. Both write the file at once when it is started, and only keep the entry in memory when the object is unbound.

**Why the tally lives in `Observations`.** A `NodeSessions` is built per row, and one drive runs many rows with one `Observations`.

**Where this task stops.** The session table is Task 11's. The headings of `host/run_exits.py` are Task 12's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/node_sessions.py`
- `devscene-flow-host/tests/test_observations.py`
- `devscene-flow-host/tests/test_node_sessions.py`
- `devscene-flow-host/tests/test_run_driver_control.py`

**Work:**

- [ ] **Refused calls.** `Observations.count_refused(agent, calls)` adds to the drive's tally and puts one `tooling-gap` entry, `Agent sessions had refused tool calls`. Its evidence lists each agent with its calls and sessions, for example `layer-implementer: 3 call(s) in 2 session(s); task-plan-writer: 1 call(s) in 1 session(s)`, agents in name order. Its cost is the total. `NodeSessions` calls it in place of its present `add`.
- [ ] **Staleness.** `Observations.report_stale(items)` puts one `tooling-gap` entry, `The plan writer reported stale or missing conventions documents`, its evidence every distinct item of the drive joined by `; `. An item whose text the file already held before this drive is left out, and with none left no entry is made. `NodeSessions` calls it when a `Launch` of `task-plan-writer` completed and the paired return document has a `corpus_staleness` list, passing its string items. Entering the file here, with the drive's commit, is what lets a later drive or the closing step find it.
- [ ] **Headings.** In `node_sessions.py`: `An undelivered dispatch was re-dispatched`, `An agent session failed for an infrastructure reason and was re-dispatched`, and `An agent session ended in error`. Evidence and cost keep their text. The module docstring states the new tally.
- [ ] **The tests.** `test_observations.py`: two agents over three calls give one entry with the expected literal; a repeated item, and an item already in the file, appear once. `test_node_sessions.py`: sessions with and without refusals; a plan writer's return with, without and with an empty `corpus_staleness`; another agent's return never reported. `test_run_driver_control.py`: the two headings it looks up.

**Deviations from plan:**

- **Assumption:** the staleness entry's cost, which the plan leaves open, is `<n> reported item(s)` — reversible, since no reader parses it.

**Verification:**

- The three edited test files pass.
- `git grep -n -i "planning" -- devscene-flow-host/src/devscene_flow_host/host/node_sessions.py` shows no string passed to `Observations`.
