### 2. The flow host README says the watcher does not launch the driver for the `docs` engine

**Site:** `devscene-flow-host/README.md`, two places:

- `## What it is`: *"and which the watcher launches for the `task` and `user_review` engines"*.
- The run driver's text under `## The command line`: *"The watcher launches it, for the `task` and `user_review` engines only (`planning_driver_ready`)"*.

**Problem.** Both sentences misstate the boundary between the `cli` layer's watcher and this package. The branch makes `cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_ready` accept `docs` when `phases.docs` is `true`, and `planning_driver_run` then launches `devscene-run-driver --engine docs`. The README text was written before the watcher change landed and was not updated after it. It also contradicts `docs/watcher.md` → **The sequence for a docs catalog run.** and `docs/flow-graph-walker.md` → `### The start of a docs catalog run`.

`.claude/context/devscene-flow-host.md` cites this README as a source for what the package is and how its command line is reached. The sentences describe the project and no step fails by following them, so this is a Should Fix under `plugin/instructions/finding_grades.md` → `## Calibration`.

**Fix.** In `devscene-flow-host/README.md`:

1. In `## What it is`, replace *"and which the watcher launches for the `task` and `user_review` engines"* with *"and which the watcher launches for all three engines"*.
2. In the second sentence, replace *"for the `task` and `user_review` engines only (`planning_driver_ready`)"* with *"for the `task` and `user_review` engines and, with `phases.docs` on, the `docs` engine (`planning_driver_ready`)"*. Keep the rest of the sentence as it is.
