# Story: Run gates `fixable: 0` park names the committed round

## Context

The run driver's Run gates row commits a round's test fix plan index and, when that plan holds no fix, pushes it and raises a `fixable: 0` park. The park must name that round and that index, because the answer reaches the plan writer only when the park's question file names the index's path.

The driver works out the round from the tree after the commit, and assumes the committed index now reads complete, so it takes the round before the derived one. That holds only when no answered question already names the index. When one does, the index reads as pending an answer, the derived round is already the right one, and the park names the round before it: round 0 on round 1. The user's answer is then paired with an index that does not exist, and the next answer-mode write repeats with the old answer alone.

The fix is one decision in the `devscene-flow-host` layer, with tests that drive the shipped graph. The graph, the plugin's Phase G prose, the round derivation itself and the park's wording are already right and stay unchanged.

**Top risks:** the round could be carried in memory instead of read from the tree, which would break a drive resumed between the commit and the park; Task 1 states that constraint. The other risk is a fix that stops the wrong name by skipping the park, which would send the walk back to the same answer-mode write without end; Task 1's first test counts the writer's dispatches in one drive.

## Phase 2 Readiness — Ordered Fix List

**This section is the single source of truth for the implementation loop.** The loop walks the `[ ]` entries below top to bottom. Only the committing role flips a marker to `[x]`: the commit step — `commit-on-branch.sh --unit` — in every flow that runs the unit loop, the orchestrator itself in the supervised flow, which runs none. No implementer changes a marker, or edits any other line of this section, in an index a run is iterating. `[ ]` markers elsewhere (sub-step bullets in per-task files) are informational only, and the commit step never touches them.

1. [x] **Task 1** — Name the committed round in the `fixable: 0` park _(layer: devscene-flow-host)_ _(points: 10)_
