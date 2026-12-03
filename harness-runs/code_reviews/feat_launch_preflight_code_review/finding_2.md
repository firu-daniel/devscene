### 2. Two documents still say the walker state holds one walk file per branch

**File:** `cli/templates/scripts/README.md` (the outer-loop family paragraph) — "keeps machine-local state in the directory `<state_dir>/.flow_walker_state/`, one file per branch"; `docs/remote-execution.md` (**The walker state.**) — "is a directory holding one walk file per branch"

**The problem.** Task 4 moved each walk to its own flow's directory: `<stateDir>/.flow_walker_state/<percent-encoded flow>/<percent-encoded branch>.json` (`devscene-flow-host/src/devscene_flow_host/host/store.py` → `walk_state_path`). Each branch now has two walk files, the setup row's and the planning row's. The branch updated `devscene-flow-host/README.md` → **The walk.** and recorded the change in `docs/flow-graph-walker.md` → **Changed 2026-12-03 (`feat_launch_preflight`).**, but two descriptions of the same directory still say it holds one file per branch:

- `cli/templates/scripts/README.md`, the sentence about `flow-walker.sh`: "keeps machine-local state in the directory `<state_dir>/.flow_walker_state/`, one file per branch". `flow-walker.sh` now writes `<state_dir>/.flow_walker_state/task_plan_writing/<branch>.json`.
- `docs/remote-execution.md` → **The walker state.**: "`<state_dir>/.flow_walker_state/` is a directory holding one walk file per branch". The bundle now carries both of the branch's walks, one under each flow's subdirectory. The paragraph's next sentence is still true, because `hr_remote_bundle_write` matches the branch's `<enc>.json` at any depth.

The story plan's `## Scope register` has no row for either sentence: neither matches its derivation entry 1's regex. The task-plan reviewer's round-2 incidental findings named both as leads. Each sentence describes the directory and gives no step that now fails, so the finding is a Should Fix.

**Fix.**

1. In `cli/templates/scripts/README.md`, in the sentence beginning "**Three of them are run by the orchestrating session:**", replace `one file per branch` with `one walk file per flow and branch, under a subdirectory named for the flow`. No other word of the paragraph changes.
2. In `docs/remote-execution.md` → **The walker state.**, replace `is a directory holding one walk file per branch;` with `is a directory holding one walk file per flow and branch, each under a subdirectory named for its flow (the setup row's and the planning row's walks among them);`. No other word of the paragraph changes.

The fix touches no test file, so it runs no test. The full suite runs later, in the Run gates phase.
