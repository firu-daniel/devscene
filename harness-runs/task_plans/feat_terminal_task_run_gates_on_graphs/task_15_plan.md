### Task 15 — Bring the shipped script texts and one check in line

**Goal:** The texts an adopter receives say how far the flow host drives a typed task run and who starts a gate round, and one `cli` check no longer asks the orchestration instructions for a step the graph now owns.

**Depends on:** Task 9. The facts: `flow-walker.sh run` and `returned` drive a typed task run until the ledger's `G` is ticked, and hand it to the session at an open `E` and after `G`. While a gate round runs a call prints `action: wait`; its `then:` is a `returned` command. The flow host starts a typed run's round through the run copy's `run-test-suite.sh`, with no launcher.

**Where this task stops.** The self-adopted copies under `scripts/` and `harness-runs/` are Task 19's. The orchestration instructions change in Task 17, which this check would refuse as it stands.

### Targets

- `cli/templates/scripts/flow-walker.sh` (header only)
- `cli/templates/scripts/run-test-suite.sh` (header only)
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/test/run-gates-park-answer.test.mjs`

**Work:**

- [ ] `flow-walker.sh`: how far `run` and `returned` drive a task run, that `returned` also goes on after an `action: wait`, for which no return file is owed, and the new action in the header's list of what these verbs print, where there is one.
- [ ] `run-test-suite.sh`: the sentence that has the run driver issue the run form only when the launcher answers `in-session` also names the flow host in a typed task run. The contract on the worker's `args` stays word for word. The wait form stays the one of a session that runs its own gates.
- [ ] `scripts/README.md` and `flow_progress/README.md`: who drives the gates, and who flips `E`, `G` and the entries after it, in a typed task run.
- [ ] `run-gates-park-answer.test.mjs`: cases (c) and (d) no longer require the origin and the lookup in the task flow's fork. In (d) that fork's `<park_answer_lookup>` row holds either the lookup or `none`, so the suite passes before and after Task 17. The user-review fork keeps both requirements, and case (g), on never opening such an answer, stays as it is. The header says why the task fork is left out.

**Verification:**

- `npm test --workspace cli -- test/run-gates-park-answer.test.mjs` passes, and it still fails for a user-review fork without the lookup, shown by a case over text held as data.
- No line of either script below its header changed.
