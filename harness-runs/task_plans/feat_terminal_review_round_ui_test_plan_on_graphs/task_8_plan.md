### Task 8 — Prove interruptions, stops and changes of route in the update

**Goal:** Prove that a round cut at any step of its UI-test plan update goes on from there, on the same route or the other: it repeats no committed update, loses none whose tick no commit holds, and commits nothing an interrupted writer left.

**Depends on:** Task 5: `round_planning_run.py` → `plant_fixed`, `kill_at_commit` for the kinds `ui-test-plan` and `ledger-flip-RU`, `kill_at_push_after`, `refuse_commit_of` and `hold_push_after` for an artifact, a headless drive cut at the writer, and a stand-in for the session that can be cut at an agent, before or after it wrote.

### Targets

- `devscene-flow-host/tests/test_terminal_ui_test_plan_interruptions.py` (new)
- `devscene-flow-host/tests/round_planning_run.py`

**Work:**

- [ ] The session cut at the writer, before it wrote and after, then the command typed again. The cut writer leaves a changed index and a new file its second run does not make. Neither is in a commit, and a copy of each is under `state/scratch/`. The same for a branch with no plan, and for a headless drive cut there that a session takes over.
- [ ] A call killed at the plan's commit, before it and after it landed, at the lone tick, at the commit of a questions' edit, and between a commit and its push. The same for a headless drive a session takes over. A session's cut or killed update is taken over by a headless drive too.
- [ ] STOP and the kill switch while the writer is out: the return is taken, nothing is committed, and the next `run` commits it with no second writer. PAUSE: the update is committed first. Three overloaded returns stop the round as `undelivered`, and the writer goes out again. Each `go_on:` names the file and the command.
- [ ] The writer's questions, its blocker, the redo limit, a refused commit and a held push, each left unanswered at the session's end, asked again by the next `run`, and gone on from once answered on either route. A question a headless run left, open or answered, is taken up by a session, and an answer the watcher archived still reaches the writer.
- [ ] A `returned` typed after the other route went on is refused with exit `1` and nothing changed.

**Verification:**

- Every case ends with the plan's files, the ledger marks and the commit subjects of the uninterrupted update. An added commit is a literal where it occurs.
- `RU` is ticked by exactly one commit in every case, and no `chore: Add UI-test plan for feat_x` that ticks it appears twice.

**Deviations from plan:**

- The plan asks that each stop's `go_on:` name the file and the command. A PAUSE placed while the writer is out prints no `go_on:`: the drive's part ends with the update's commit, so the action is `done`. `test_terminal_review_round.py` → `test_a_pause_while_the_updates_writer_is_out_waits_for_the_updates_commit` already holds this. Three overloaded returns name the command alone, since there is no file to delete.
- A headless drive that takes over a session's round first commits the ledger with `R4` skipped, `chore: Add flow-progress ledger for feat_x`. Those cases end with that commit and that mark besides the uninterrupted update's.
