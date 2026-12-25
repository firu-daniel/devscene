### Task 13 — Bring the shipped script texts in line

**Goal:** The shipped `flow-walker.sh`, the scripts README and the flow-progress README say that a typed task run is driven up to its implemented plan.

**Depends on:** Task 7. `run` and `returned` with `--engine task` drive the setup, the planning and the implementation. `action: done` comes once the ledger's `A` is ticked, and `next:` names the first open entry after it.

**Where this task stops.** No graph file changes: `task_implementation.graph.json` names no caller, and a changed graph would make every run in flight ask about it. The commit script's own text is Task 1's. The copies outside `cli/` are Task 17's.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`

**Work:**

- [ ] `flow-walker.sh`, header only: in `USAGE`, *"a task run up to its committed plan (`task`)"* becomes a task run up to its implemented plan. Correct any other header sentence that puts the end at the plan.
- [ ] `scripts/README.md`: the same where it names the walker, and that `flows/task_implementation.graph.json` is walked for a typed run too.
- [ ] `flow_progress/README.md`: on a delivery run typed in a terminal the flow host flips the screening, planning and implementation entries, and the session flips the entries after them.

**Verification:**

- `git diff` of `flow-walker.sh` touches comment lines alone.
- `git grep -n "committed plan" -- cli/templates/scripts/flow-walker.sh cli/templates/scripts/README.md` finds no sentence that ends a typed task run there.
