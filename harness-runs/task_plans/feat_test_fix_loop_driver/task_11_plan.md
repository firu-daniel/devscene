### Task 11 — Drive the fix loop and the round-cap park end to end

**Goal:** Show each of the task prompt's *Done when* items with the shipped Run gates graph, a stubbed launcher and stubbed agents.

**Depends on:** Tasks 1 to 9. The behaviour driven here, in one place: a `fail` is planned, gated and committed; each open finding gets one `layer-implementer` session, one `--unit review_item --plan <index> --id <K>` commit and one push; with none open the next round's gates run; a `fail` at round 5 parks.

### Targets

- `devscene-flow-host/tests/test_run_gates_drive.py`

**Work:**

- [ ] **The fixture.** Give the planted configuration a `cli` layer. Make `_OPEN` and `_DONE` real indexes: the `## Phase 2 Readiness — Ordered Fix List` section, entries `N. [ ] **Finding K** — <title> _(layer: cli)_`, and one `### K. <title>` heading each. Extend the stub wrapper: with `--unit review_item` it ticks the entry its `--id` names and commits the index with the work file the fake implementer wrote, printing `plan_flipped:`; with `--require-work` and no work file it exits 5. Add a `restore-run-copy.sh` stub that logs its call and prints `restored: none`. The fake implementer writes its work file through `writes`.
- [ ] **Rewrite the four cases that asserted a hand-off.**
  - The case ending `…_then_hands_off_at_g4`: with two findings whose ids differ from their positions, round 1 fails, both findings are fixed in the plan's order, one commit each, and round 2 passes. One drive, `RunGatesOutcome("handed_off", (), None)`, the ledger ticked, the launcher called for rounds 1 and 2, and no hand-off line.
  - `test_a_gate_fail_revises_against_its_findings_file_and_regates_at_the_next_index`: the same assertions on the revision, then the fix and a passing round 2.
  - `test_a_tracked_open_index_hands_off_to_g4_without_launching`: the drive fixes the open finding before any launch, then launches round 2.
  - `test_a_fail_at_the_round_cap_dispatches_nothing_and_hands_off_at_g`: now parks; see below.
- [ ] **Add the loop's cases.**
  - Round 2 also fails: it gets its own plan, the second implementer prompt names round 2's finding file, and round 3 passes.
  - The second finding's implementer returns `already_passing`: it is committed without `--require-work`, its progress line carries `already passing: <cause>`, and the next round runs.
  - STOP, and separately PAUSE, planted when `Item 1 committed:` is narrated: the drive halts; the next one starts at finding 2, with no launch before its commit and no second commit for finding 1.
  - Finding 1 returns `blocker` in round 1: one park naming `Finding 1 of gate round 1`. Answered, finding 1's next prompt carries the answer, the pair is in that drive's `consumed`, and round 2's finding 1, fixed in the same drive, gets a prompt without it.
- [ ] **Add the round-cap cases**, with four complete indexes and logs planted for rounds 1, 2 and 5.
  - The park: one question raised by `task_run_gates gates`, naming those three logs and not rounds 3 and 4, round 4's index, and the resolved `task_round_5.commit`; no agent call, no commit, `RunGatesOutcome("park", (), None)`. A second drive before the answer runs nothing.
  - Answered, with the launcher answering the same `fail`: a second question, pair 1 consumed, still no agent call.
  - Answered, with the launcher answering `pass`: `G` is ticked.
- [ ] **The header.** Restate the rule for the new routes, and remove the sentences that say the driver hands off at G.4 and that a round-cap `fail` only dispatches nothing.

Each *Done when* item is one named case or more. The half of the third item about the other phases' loops is `tests/test_entry_loop_graph.py` → `test_already_passing_escalates_on_the_default_variant`, unchanged, and Task 10's check on the shipped graphs.

**Verification:**

- `tests/test_run_gates_drive.py` passes, and `"G: the engine session runs Phase G from here"` is expected by the `in-session` case alone.
- Every expected line is a literal from the rules of this plan, and no case asserts a duration.
