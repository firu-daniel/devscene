### Task 12 — Name the task engine in the shipped walker script and graphs

**Goal:** The shipped `flow-walker.sh`, the two task graphs and the scripts README say that a task run typed in a terminal uses `run` and `returned` for its start and planning.

**Depends on:** Task 7. `devscene-flow-walker run` and `returned` accept `--engine docs` and `--engine task`; for `task`, `action: done` carries `next: <ledger entry>` in place of `summary:`, and `reason:` may also be `graph-change`.

**Where this task stops.** The script already passes every argument through, so only its header changes. A changed graph file changes the run's graph digest: a run in flight asks once whether to go on with the new graphs.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/flows/task_setup.graph.json`
- `cli/templates/scripts/flows/task_plan_writing.graph.json`
- `cli/templates/scripts/README.md`
- `cli/test/flow-walker-hand-off.test.mjs`

**Work:**

- [ ] `flow-walker.sh`, header only: the two `USAGE` lines read `--engine <docs|task>`; the paragraph on who calls them names the session of a docs catalog run and of a task run up to its committed plan; `OUTPUT` gains `next:` and `graph-change`; `EXIT CODES` says `an --engine other than docs or task`.
- [ ] The two graphs, `description` only: `task_setup` is no longer read by the run driver alone, and `task_plan_writing` is walked by the run driver and `run`/`returned` in-process, and by `start`, `next` and `current` for semi-autonomous planning. No node, edge or vocabulary changes.
- [ ] `README.md`: the same facts where it names the walker and the two graphs.
- [ ] `flow-walker-hand-off.test.mjs`: the hand-off cases of `run` and `returned` also run with `--engine task`, the arguments passed through unchanged with `--flows` and `--main-repo` last; a missing environment refuses `run --engine task` with exit `2`, nothing on stdout and the line naming `flow-host-provision.sh`.

**Verification:**

- The test file passes, its docs cases unchanged.
- `git diff` of the two graph files touches the `description` line alone, and of `flow-walker.sh` comment lines alone.
