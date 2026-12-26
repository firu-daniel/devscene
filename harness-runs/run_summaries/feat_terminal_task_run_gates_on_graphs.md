# Run summary — feat_terminal_task_run_gates_on_graphs

## Task run

**Outcome:** ready for review — 51 commit(s) on feat_terminal_task_run_gates_on_graphs ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 21 of 21 done (325 of 325 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 3 of 3 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 3 of 3 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 1, covering type check and tests, with 0 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_terminal_task_run_gates_on_graphs/statistics.md
- **Improvement observations:** 4 observation(s) logged → harness-runs/improvement_observations/feat_terminal_task_run_gates_on_graphs.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: a file with a `filter` attribute (Git LFS) counts as uncommitted, as `uncommitted_changes` lists it. In a repository with one, deleting `.commit` over a clean tree does not give a typed run a fresh round, while deleting `.verdict` does. Reversible: one condition in `started_round.py`.
- Task 4: at `commit_plan`, where the current round has no plan on disk, the plan before it is judged. A landed plan with no open entry moves `resolve_gate_round` on before the walk leaves the node, and the next round's plan, which nobody has started, would be named as open. Reversible: one condition in `gate_units.py`, with its own test cases.
- Task 4: at the fix nodes the round is read as it is on disk, so a tick of the last fix that no commit holds must be taken back before `TaskFiles` is built, which Task 8 does. Reversible: stated under *"Deliberately not covered"* in `gate_units.py`.
- Task 5: a `landed_wrong` of the plan's commit with `NOT_LANDED_REASON` made no commit, so it leaves the unit open; closed, the plan's files would count as the user's at the retry. Reversible: one condition in `terminal_gates.py`, with its own test case.
- Task 5: at `resolve_gate_round` the user's files are checked before the call, over the round's arm, so a refused round is not narrated as running. Reversible: the order of two calls.
- Task 6: `GateFixLoop.restored` lets the `RecordError` of an index it cannot read propagate, as `resolve_gate_round` does; reversible, since nothing calls it before Task 7.
- Task 7: the title and wording of `users_files_park.md` follow `loop_templates/users_files_park.md`, since the plan gives no text; reversible, as nothing parses either.
- Task 9: the test-only variable is named `PD_TERMINAL_CALL_SECS`, since the plan gives no name; reversible, as only tests set it.
- Task 10: a refused start is not counted as a start, since no round began; reversible, in `fake_launcher.py` alone.
- Task 10: `runs_on(kills_driver=True)` was added so that Task 12 can leave a round running behind a killed headless driver; reversible, as nothing but the tests uses it.
- Task 11: where the user deletes the round's file before answering, the stand-in session answers and types `run` again instead of the printed `then:`; reversible, in the new suite alone. The other questions are answered through `then:`.
- Task 12: the round's process in the STOP, kill-switch and PAUSE cases is a real `sleep` that leads its own group, listed by a planted `ps`, because the planted rounds are files alone; the test removes the dead round's `.running` file itself. Reversible, in the new suite alone.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. Two rules are falsified. (1) Under Errors, that run_gate_round runs the run copy's run-test-suite.sh only after the main checkout's launcher answered in-session: in a task run typed in a terminal the flow host starts it without asking the launcher. (2) Under Errors, that run and returned drive the task engine up to the ledger's C2f: they now drive it up to G, handing over to the session at an open E and after G. Follow-up: a supervised /devscene:analyze devscene-flow-host re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. The rule under Cores, forks and the single-owner rule that the session of a task run typed in a terminal commits nothing until C2f is resolved is no longer complete: the session commits during the interactive tests (E), the flow host makes every commit of the gates up to the tick of G, and the session commits again from the documentation phase on. Follow-up: a supervised /devscene:analyze plugin re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/devscene-flow-host.md. Two rules are falsified. (1) The rule that `run` and `returned` drive the task engine up to the ledger's `C2f`: they now drive it through `G`, handing over at an open `E`. (2) The rule that the run copy's `run-test-suite.sh` runs only after the main checkout's launcher answered `in-session`: a task run typed in a terminal starts it without asking the launcher. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule: .claude/context/plugin.md. The rule that the session of a task run typed in a terminal commits nothing until `C2f` is resolved, the flow host making those commits, is incomplete: the flow host also makes every commit of the gates up to the tick of `G`, and the session commits only for the interactive tests and from the first entry after `G`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/devscene-flow-host.md. Two rules under `## Errors` are falsified. (1) That `run_gate_round` runs the run copy's `run-test-suite.sh` only after the main checkout's launcher answered `in-session`: in a task run typed in a terminal the flow host starts it and asks no launcher. (2) That `run` and `returned` drive the task engine up to the ledger's `C2f`: they now drive it up to `G`, handing over to the session at an open `E` and after `G`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - branch-reviewer: stale-rule: .claude/context/plugin.md. The rule under `## Cores, forks and the single-owner rule` that the session of a task run typed in a terminal commits nothing until `C2f` is resolved is incomplete: the flow host also makes every commit of the gates up to the tick of `G`, and the session commits only for the interactive tests and from the first entry after `G`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/devscene-flow-host.md. Two rules are falsified. (1) Under `## Errors`, first bullet: the run copy's `run-test-suite.sh` runs only after the main checkout's launcher answered `in-session`; in a task run typed in a terminal the flow host starts it without asking the launcher. (2) Under `## Errors`, last bullet: `run` and `returned` drive the task engine up to the ledger's `C2f`; they now drive it through `G`, handing over at an open `E`. Follow-up: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - skeptic-reviewer: stale-rule: .claude/context/plugin.md. Under `## Cores, forks and the single-owner rule`, the rule that the session of a task run typed in a terminal commits nothing until `C2f` is resolved, the flow host making those commits, is incomplete: the flow host also makes every commit of the gates up to the tick of `G`, and the session commits only during the interactive tests and from the first entry after `G`. Follow-up: a supervised `/devscene:analyze plugin` re-run or a hand edit.
