### 2. The round's Run gates graph says `flip` ticks `G`, but for a round it ticks `RG`

**File:** `cli/templates/scripts/flows/user_review_run_gates.graph.json` (top-level `"description"`) — "on pass, flip ticks G and push pushes the branch"

This graph's `description` was copied from `task_run_gates.graph.json` and still says that `flip` ticks `G`. In this graph, `flip_run_gates` runs through the `RunGatesFunctions` that `host/review_gates_run.py` → `run_review_gates_row` builds with `entry=USER_REVIEW_RUN_GATES_ENTRY`. It flips and commits `RG` and never touches `G` (`devscene-flow-host/src/devscene_flow_host/host/run_gates.py` → `flip_run_gates`, *"Then it flips `entry`"*). The same description also correctly says the walk ends at `gates_end` on the `fix` arm and on `in-session`, so the `G` is the one wrong word in it. No program routes on the description, so no step fails: Should Fix.

**Fix:** in the `"description"` string, replace `on pass, flip ticks G and push pushes the branch` with `on pass, flip ticks RG and push pushes the branch`. Change nothing else in the file. Make the identical edit in `scripts/flows/user_review_run_gates.graph.json`, the self-adopted copy, so the two files stay byte-identical (`docs/instruction-files.md` → `### The fixes loop`, *"both copies of the graph"*).

The graph's bytes are part of the run's recorded graph hash, so a round already in progress parks once on the graph-change question. The task prompt's `## Decided` accepts that (*"It may park once on the graph-change question."*). This fix edits no test file; the tree guards its change selects still run. The byte-for-byte comparison and the graph schema check run with the full suite, in the Run gates phase.
