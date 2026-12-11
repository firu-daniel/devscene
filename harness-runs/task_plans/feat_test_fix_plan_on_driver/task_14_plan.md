### Task 14 — Drive the grown Run gates row end to end along every G.2 / G.3 route

**Goal:** Show the pieces composed. Over a planted repository, the shipped `task_run_gates` graph, driven through `run_gates_row`, takes every route the core's G.0–G.3 and G.5 settle for the driver: plan written and handed off; gate revision; the `fixable: 0` park, still parked, answered, and its two answer outcomes; a writer escalation with and without the clause; the round-cap hand-off; and a stale draft cleared.

**Depends on:**
- **Task 1**: the graph, its nodes `resolve`, `gates`, `write`, `answer`, `gate`, `revise`, `commit_plan`, `plan_push`, `route`, `flip`, `push` and `gates_end`.
- **Tasks 4–9 and 12**:
  - `RunGatesRequest`'s new fields `plugin_dir`, `plugin_dir_added`, `command`, `shared_args`, `venv` and `scratch`;
  - `RunGatesOutcome(kind, consumed, next_entry, session_rows)`;
  - the park origins `Phase G test-fix-plan-writer` and `Phase G architecture-reviewer gate`, raised as `<origin> (Run gates, round <j>)`;
  - the narration lines Task 8 names;
  - G.3's argv `--unit review_plan_file --plan <test_fix_plan_path> --extra <test_fix_review_folder>`, with no `--flip`.

**Where this layer stops.** Test only, no source change. The existing harness stays: `fake_launcher.plant_launcher`, the stub commit wrapper and push script logging to `calls.log`, `PD_GATE_POLL_SECS=0` (`harness-runs/lessons.md` → *"…read that backoff from a test-only environment override"*), and `_empty_process_table`. Each agent session is `fake_planning_agent.py`, with every return scripted per case in the shapes the two return schemas declare. The scripted writer writes the index and `finding_<N>.md` its return names, because the executor checks the file (*"…the same change makes every path that stands in for that producer write the field too"*). Every expected value is a literal written from this file and the core, never taken from the code under test.

### Targets

- `devscene-flow-host/tests/test_run_gates_drive.py`

**Work:**

- [ ] **Rewrite the two cases whose route changed.**
  - `test_no_index_and_a_fail_hands_off_at_g_with_no_commit` becomes **a fail writes, gates, commits and hands off**. Round 1 `fail`, then `write` returns `fixable: 1` with one `[ ]` entry, then `gate` returns `PASS`. `calls.log` holds G.3's argv, then a push. The outcome is `handed_off` with `next_entry` `G`, and the log narrates `G: round 1's test fix plan has open entries; the engine session runs G.4`.
  - `test_an_answered_not_fixable_index_hands_off_to_g2_without_launching` becomes **an answered `fixable: 0` index enters answer mode without launching**. The `answer` prompt ends ` Park answer: <q> + <a>.`
- [ ] **Gate revision.** The gate returns `FAIL` with a findings file, then `PASS`. The `revise` prompt is `Revise the test fix plan at <index> per architecture findings: <findings file, repo-relative>.` with no clause, and the second gate prompt carries `iteration: 1` when `review_0.md` exists.
- [ ] **The `fixable: 0` park, end to end, over three drives.**
  - **Drive 1.** `write` returns `fixable: 0`, with the index holding a `## Not fixable on this branch` section and no entry. That commits and pushes, then parks: one question titled `Phase G test-fix-plan-writer`, naming the index, `G` still `[ ]`.
  - **Drive 2**, unanswered: narrates the still-parked line and launches and dispatches nothing.
  - **Drive 3**, answered: the `answer` dispatch's prompt ends with the pair.
  - **Two variants of drive 3.** In (a) the answer writes `Park answer consumed:` with `fixable: 0`: commit, `rerun`, then round 2's launch, with the pair's index in `consumed`. In (b) it returns `fixable: 1`: gate `PASS`, commit, then a hand-off at `G` with the pair consumed.
- [ ] **Escalations and the cap.**
  - A no-clause `write` returning `questions` parks without the index path.
  - An answer-mode `answer` returning `questions` parks naming it.
  - Four complete round indices plus a round 5 `fail` give `capped`: a hand-off at `G` with no dispatch and no commit, narrating `G: round 5 failed at the cap of 5 gate runs; the engine session escalates from G.1`.
  - An untracked round-1 draft index planted before the drive is removed before `write` and narrated.
- [ ] **Header and kept cases.**
  - Update the module header's rule and *"Deliberately not covered"*: the cap's escalation naming every log is the engine session's, and the G.4 fix loop is a later item.
  - Keep every existing case that still holds unchanged: pass, in-session, `fix` arm, round 2, refusal, PAUSE, STOP, and never starts.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py` passes, with no case asserting a duration.

**Deviations from plan:**
- **Assumption:** the stub commit wrapper now also stages the `--plan` and `--extra` paths it is given (when they exist) and commits with `--allow-empty`, since a wrapper staging only the ledger would leave G.3's index untracked and `route` refuses it; reversible by reverting `_WRAPPER`. Its logged argv line is unchanged, so every kept case's `calls.log` assertion holds as before.
- **Assumption:** on the G.2 routes the narration is asserted as an ordered subsequence (`_in_order`) plus the last line, not as the whole list, because `NodeSessions`' own per-session lines are not literals this file or the core states; the gate-only routes (pass, cap, refusal, PAUSE, STOP, never starts) keep whole-list assertions. Reversible by tightening to `lines ==` once those lines are stated.
- **Assumption:** the rewritten route 5 scripts its `answer` dispatch as `fixable: 1` so the drive completes; it asserts answer mode, no launch and the prompt's ` Park answer: <q> + <a>.` ending, and leaves the two answer outcomes to the `fixable: 0` park's variants (a) and (b).
