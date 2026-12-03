### 2. The ledger's open mark and the graph-file suffix are retyped in second modules instead of imported from one owner

**File:** `devscene-flow-host/src/devscene_flow_host/host/phases.py` (module constants) — "_OPEN: Final = \" \"" and "GRAPH_SUFFIX: Final = \".graph.json\""

`.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires this: *"A record's fixed file name, directory name and fixed in-record literals are module-level `Final` constants in the module that reads or writes them, and another module imports them from there."* This branch breaks that rule twice:

- **The ledger's open mark `" "`** is a fixed in-record literal of the flow-progress ledger, read by `records/ledger.py`. That module owns `DONE_VALUE` (`"x"`) and `SKIPPED_VALUE` (`"-"`) but spells the open value inline (`_MARK_VALUES` → `(OPEN_MARK, " ")`, `_LEDGER_MARKS`). The branch then adds two private copies of it in the host layer: `host/phases.py` → `_OPEN: Final = " "`, read by `first_open_entry`, and `host/engine_run.py` → `_OPEN: Final = " "`, read by `_ended_fault`.
- **The graph-file suffix `".graph.json"`** already had an owner, `commands/flow_walker.py` → `GRAPH_SUFFIX`, read by `_graph`. The branch adds a second `GRAPH_SUFFIX` in `host/phases.py`, read by `graph_file`. Two values now name where a flow's graph lives: one for the flow walker, one for the run driver and the graph hash.

Nothing gives a wrong result today, because each copy holds the same value. A later edit to one copy would make the run driver and the flow walker look for different graph files, or make `first_open_entry` stop agreeing with `read_ledger_entries`, with no compile error and no failing test.

**Fix:** give each literal one owner and import it everywhere else. `commands` may import `host`, and `host` may import `records` (`.claude/context/devscene-flow-host.md` → `## The internal layers`).

1. In `devscene-flow-host/src/devscene_flow_host/records/ledger.py`, add `OPEN_VALUE: Final = " "` directly above `DONE_VALUE`. Use it in `_MARK_VALUES` (`(OPEN_MARK, OPEN_VALUE)`) and in `_LEDGER_MARKS` (`{DONE_VALUE: DONE_VALUE, SKIPPED_VALUE: SKIPPED_VALUE, OPEN_VALUE: OPEN_VALUE}`).
2. In `devscene-flow-host/src/devscene_flow_host/host/phases.py`, delete `_OPEN: Final = " "`. Import `OPEN_VALUE` with the existing `from devscene_flow_host.records.ledger import …` line, and write `entry.mark == OPEN_VALUE` in `first_open_entry`. Keep `GRAPH_SUFFIX` here as the one owner.
3. In `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`, delete `_OPEN: Final = " "`. Add `OPEN_VALUE` to the existing `from devscene_flow_host.records.ledger import …` line, and write `entry.mark == OPEN_VALUE` in `_ended_fault`.
4. In `devscene-flow-host/src/devscene_flow_host/commands/flow_walker.py`, delete `GRAPH_SUFFIX: Final = ".graph.json"` and add `from devscene_flow_host.host.phases import GRAPH_SUFFIX`. `_graph` keeps reading `GRAPH_SUFFIX` unchanged.

No test file names either constant (`git grep -n "GRAPH_SUFFIX\|_OPEN\b" -- devscene-flow-host/tests` returns nothing), so this fix edits no test file and runs none. The unit loop's tree guards for `devscene-flow-host/src/devscene_flow_host/**` still apply.
