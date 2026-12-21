# Run summary — feat_user_review_test_fix_loop_driver

## Task run

**Outcome:** ready for review — 48 commit(s) on feat_user_review_test_fix_loop_driver ahead of origin/dev, 0 not on the remote (measured before this file's own commit)

### Phases

- **Tasks:** 18 of 18 done (265 of 265 story points)
- **Business-parity review:** not enabled (authority: phases.parity is false on the phases: line the run's ledger recorded)
- **Architecture review:** 2 of 2 findings fixed
- **Branch review:** converged on attempt 1
- **Review fixes:** 1 of 1 findings fixed
- **Skeptic review:** 1 of 1 net-new findings fixed
- **QA:** not enabled (authority: phases.qa is false on the phases: line the run's ledger recorded)
- **Run gates:** passed on round 2, covering type check and tests, with 1 test fix(es) landed across the rounds
- **Docs:** not enabled (authority: phases.docs is false on the phases: line the run's ledger recorded)
- **Branch statistics:** `100%` (pre-user-review), written to harness-runs/branch_statistics/feat_user_review_test_fix_loop_driver/statistics.md
- **Improvement observations:** 5 observation(s) logged → harness-runs/improvement_observations/feat_user_review_test_fix_loop_driver.md
- **Clarification digest:** nothing to write

### To check in your review

**Assumptions:**
- Task 2: Without `round_line`, the pairs are read exactly as before, with top-level and archived pairs each filtered by `_raised_by_graph` before they are merged. With `round_line`, the top-level indices that decide `archived` are every top-level answered pair, unfiltered, as the plan states. This is reversible: it is one branch of the constructor.
- Task 3: `GateFixLoop.last_failed` follows the round `functions(j)` was last called with, or the round `_open_round` last resolved for `prompt` or the executor. Changing the rule touches only that property and its two setters, so it is reversible.
- Task 5: the shipped `user_review_run_gates.graph.json` has no `implement`, `review`, `limit`, `advance` or `commit` node until Task 8, so the new cases build their `Stop` by hand at those node ids over the real graph as it stands; `act_on_loop_exit` reads only the graph's `flow` for a `Stop`, so nothing changes once Task 8 lands the nodes.
- Task 5: `resolve_gate_round` runs through `asyncio.to_thread`, as `_Parks.write` runs `write_park`, since it reads git; the value passed on is the plan's.
- Task 9: `k`, the round whose index `FixItemAnswers` reads, is taken after `start_round_fixes` runs. That restore leaves the committed test fix plan indices alone, so moving the read before it changes nothing, and moving it is reversible.
- Task 9: the stub commit wrapper in `tests/test_review_gates_run.py` stages every change outside the state directory plus the plan and the `--findings` folder. It stands in for `unit-commit-lib.sh`'s stage set, which the `cli` suite owns, and can be swapped for Task 12's shared drive run.
- Task 10: an index `unfinished_fix` cannot read shows no started test fix, and the round Run gates row reads that index itself. This is reversible: if the error should propagate, remove the `try`, and change that existing case's fixture to a readiness-shaped index.
- Task 12: the task-run isolation case plants a task run's review file under `state/test_fix_point_reviews/feat_x_task_round_1/item_1/`. `host/fix_loop.py` → `gate_fix_row` gives a task run's fixes no findings folder, so no rule fixes that path. Moving it is a one-line change to `_TASK_REVIEW`.
- Task 13: "reviewed `PASS` in that same walk" is checked over the sessions of the drive that made the fix's commit. For each layer in the entry's `_(layer: …)_` tag, a `layer-reviewer` session for that finding and layer must come after the layer's last `layer-implementer` session, and the review file it names must hold `verdict: PASS` at the commit. Reversible: the check is the suite's `_assert_reviewed`.
- Task 13: a test drive takes no real time, so the case that halts before the next fix makes its second fix two-layer (`app, server`): 3900 seconds at `pick`, against 1980 for the one-layer first fix. `HARNESS_JOB_DEADLINE_EPOCH` is set 3000 seconds ahead, and `R3` is reopened so the fixes row runs first and the drive "has already worked". Reversible: the deadline and the second fix's layers are literals in that case.
- Task 18: step 5 of `docs/watcher.md` names a test fix layer's fifth failed review as a park, says an answer about a test fix reaches that fix of that gate round and round alone, and says to commit your own edit before resuming an interrupted test fix. This mirrors step 3's wording for the round's fixes, and it is reversible as a prose edit.

**Dispositioned units:**
- none

📌 Dispatch additions: none

### Owed before branch merge

- **Manual setup:** none
- **Dispositioned units to settle:** none
- **Unpushed commits:** none

### Owed after branch merge

- **Corpus staleness:**
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md → ## Records, and which one is the truth, the rule on the facts run_engine sets on EngineRequest: it states that `fix_unfinished` is handed the fix row, but after Task 10 it is also true when a user-review round's test fix was left unfinished (host/open_review_gates.py → unfinished_gate_fix) and is handed to the round's Run gates row as `fix_unfinished` (host/review_gates_run.py → run_review_gates_row). The restatement: `fix_unfinished`, read before the graph-change gate and before any row runs, is handed to the fix row and to the user-review Run gates row. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md → `## Records, and which one is the truth`: the bullet listing the facts `run_engine` alone sets on `EngineRequest`, and the row each is handed to, says `fix_unfinished` and `fixes_planned` are both handed to the fix row. After Task 10, `fix_unfinished` is also handed to the user-review Run gates row (`fix_unfinished=request.fix_unfinished`). The restatement adds that row to `fix_unfinished`'s recipients. Route: a supervised `/devscene:analyze .claude/context/devscene-flow-host.md` re-run or a hand edit.
  - plan writer: stale-rule — .claude/context/devscene-flow-host.md → `## Records, and which one is the truth`, the rule that nothing passes between phases in memory except the facts `run_engine` alone sets on `EngineRequest`: it says `fix_unfinished` and `fixes_planned` are 'both handed the fix row', but after Task 10 `fix_unfinished` is also handed the user-review Run gates row (`run_review_gates_row(..., fix_unfinished=request.fix_unfinished)`). Restatement: `fix_unfinished` is handed the fix row and the user-review Run gates row; `fixes_planned` the fix row only. Route: a supervised `/devscene:analyze devscene-flow-host` re-run or a hand edit.
  - branch-reviewer: stale-rule — .claude/context/devscene-flow-host.md → `## Records, and which one is the truth`, the bullet "The records are the source of truth, re-read on every arrival": it states that `fix_unfinished` and `fixes_planned` are "both handed the fix row", but this branch's `host/engine_run.py` → `_run_review_gates_row` also hands `fix_unfinished` to the user-review Run gates row (`run_review_gates_row(..., fix_unfinished=request.fix_unfinished)`), and `EngineRequest`'s docstring now says so. Follow-up: a supervised hand edit of that bullet, or `/devscene:analyze .claude/context/devscene-flow-host.md`.
