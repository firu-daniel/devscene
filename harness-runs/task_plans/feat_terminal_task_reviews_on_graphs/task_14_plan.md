### Task 14 — Bring the shipped script texts and one check in line

**Goal:** The shipped scripts' texts say that a typed task run is driven through its reviews, and the check on review questions no longer asks the autonomous orchestration file for a step the flow host now takes.

**Depends on:** Task 8. `run` and `returned` with `--engine task` drive the setup, planning, implementation and reviews. `action: done` comes once the ledger's `C2f` is resolved, and `next:` names the first open entry after it. The flow host records the reviewers' reports itself.

**Where this task stops.** No graph file changes: the four review graphs name no caller, and a changed graph would make every run in flight ask about it. The commit script's text is Task 1's. The copies outside `cli/` are Task 18's. `run-summary.sh` keeps its `report` verb, with no change to what it does.

### Targets

- `cli/templates/scripts/flow-walker.sh`
- `cli/templates/scripts/run-summary.sh`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/test/review-questions-park.test.mjs`

**Work:**

- [ ] `flow-walker.sh`, header only: in `USAGE`, *"a task run up to its implemented plan"* becomes a task run up to the end of its reviews' fixes. `run-summary.sh`, header only: the sentence that has the session of a typed flow call `report` says that no flow's session does, since the flow host records the reports.
- [ ] `scripts/README.md`: the same where it says how far `run` and `returned` drive a task run, and that the four review graphs are walked for a typed run too.
- [ ] `flow_progress/README.md`: on a delivery run typed in a terminal the flow host flips the screening, planning, implementation and review entries, and the session flips the entries after them.
- [ ] `review-questions-park.test.mjs`: cases (c) and (d) no longer read the two origins and the `Review park: ` line from `plan_orchestration_instructions_autonomous.md`. The core keeps both, the semi-autonomous fork runs it, and the headless side is held by the flow host's own suites. Case (c)'s flipped literal moves to the core. The `<ask>` row is still required of both forks. The header says why the autonomous fork is not a site. This lands before Task 16 removes the text, so the check is green in between.

**Verification:**

- `git diff` of the two scripts touches comment lines alone.
- `git grep -n "implemented plan" -- cli/templates/scripts cli/templates/state-dir` finds no sentence that ends a typed task run there.
- `cli/test/review-questions-park.test.mjs` passes, and each case still rejects its flipped literal.
