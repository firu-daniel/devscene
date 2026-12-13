### Task 1 — Name the committed round in the `fixable: 0` park

**Goal:** Make the Run gates row's `not_fixable` park name the round and the test fix plan index that `commit_test_fix_plan` just committed, whether or not that index still reads as pending an answer, so the park's answer reaches the next answer-mode write on that index.

**The defect.** `host/run_gates_run.py` → `_gates_park` re-resolves the round from the tree and, for `NOT_FIXABLE_OUTCOME`, always takes `resolved.number - 1`. `host/gate_rounds.py` → `resolve_gate_round` counts the committed index of round `j` complete only when it is not pending an answer. It is pending when it has no readiness entry and no `Park answer consumed:` line, is the highest-numbered index, and an answered question file (top level or `answered/`) contains its path. Then `resolved` is already round `j` on the `answer` arm, and the park names `j - 1`. Two routes reach this:

- an answer-mode write returns `fixable` `0` and leaves out the `Park answer consumed:` line;
- an earlier answered park of the same round contains the index path, for example the writer's `error` park, which quotes `test-fix-plan-writer returned and wrote no <index path>`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` — `_gates_park` and the module docstring.
- `devscene-flow-host/tests/test_run_gates_drive.py` — the driven cases and the file's header.

**Work:**

- [ ] `run_gates_run.py` → `_gates_park`: for `NOT_FIXABLE_OUTCOME`, take `resolved.number` when `resolved.arm == ANSWER_ARM`, else `resolved.number - 1`. `under_clause` stays `False` for this reason, and every other reason is unchanged. Keep the round derived from the tree: do not store it in `GatesMemory` or on the functions object, since a drive resumed at `unfixable_push` starts with neither. Do not change `resolve_gate_round`, the graph or what `commit_test_fix_plan` answers: an `unfixable` commit must keep going to the park, because sending it back to `resolve` would repeat the answer-mode write without end.
- [ ] `run_gates_run.py` docstring, the bullet opening *"a `Stop` bound `ESCALATE_BINDING` whose reason is in `GATES_PARK_REASONS`"*: replace the `not_fixable` sentence, which says the tree always reads the committed index complete. State both readings: complete, so the round is `resolved.number − 1`; or still pending an answer because an answered question names it, so the round is `resolved.number`.
- [ ] `test_run_gates_drive.py`, the missing-line route. Add a case beside `test_an_answered_not_fixable_park_is_written_in_answer_mode_then_round_two_runs`, on the `_not_fixable_park` setup, over three drives:
  - Script the writer to return `fixable` `0` three times: `_NOT_FIXABLE`; then a changed text with no entry and no `Park answer consumed:` line; then a text with that line naming both answer files.
  - Drive 1 parks as `question_1.md`; write `answer_1.md`.
  - Drive 2 parks with `consumed` `(1,)`. It dispatches the writer exactly once and launches no gate round. `question_2.md` opens `# Phase G round 1: nothing on the test fix plan is the branch's to fix`, carries the line `Test fix plan: <round 1's index>`, and contains neither `round 0` nor `round_0`.
  - Move pair 1 into `answered/`, as the watcher does for a consumed pair, and write `answer_2.md`.
  - Drive 3's writer prompt ends with the `Park answer:` clause holding both pairs, pair 1 by its `answered/` paths and pair 2 by its top-level paths, joined by `; `. The committed round 1 index is the third text, round 2's gates run and pass, and the outcome is `handed_off` with `consumed` `(1, 2)`.
- [ ] `test_run_gates_drive.py`, the earlier-park route. Add a case whose launcher fails round 1 twice:
  - Drive 1's writer returns without writing the index, as in `test_a_writer_return_with_no_index_parks_quoting_the_failed_check`, so `question_1.md` contains the index path; write `answer_1.md`.
  - Drive 2's writer writes `_NOT_FIXABLE` with `fixable` `0`. `question_2.md`, raised by `task_run_gates unfixable_push`, names round 1 in its title and round 1's index in its `Test fix plan:` line.
  - Write `answer_2.md` and assert that `resolve_gate_round` then answers round 1, arm `answer`, with pairs 1 and 2 in that order.
- [ ] `test_run_gates_drive.py`, the ordinary park on a later round. Add a case with round 1's index committed as `_DONE` and round 2 failing: the writer writes round 2's index with no entry, no pair is answered, and `question_1.md` names round 2 in its title and round 2's index in its `Test fix plan:` line. Give `_returned` an index parameter defaulting to `_INDEX_1` rather than copying the helper. In `test_a_not_fixable_plan_is_committed_pushed_then_parked_and_stays_parked`, the same park on round 1, also assert the round 1 title. Extend the module docstring's rule with the two pending routes and the later round.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_drive.py`, run from the repository root, passes.
- The missing-line case and the earlier-park case each assert round 1 and its index in `question_2.md`; by reading, both would fail against `resolved.number - 1` alone, which names round 0.
- The round 1 and round 2 ordinary parks, with no answered pair, name the round and index they named before the change.
- Every expected value in the new cases is a literal written from this file, never taken from the code's output.
