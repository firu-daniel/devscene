### Task 5 — Name the round's ledger entry in the not-fixable park

**Goal:** Make the park on a test fix plan with nothing fixable offer only routes a user-review round can carry out, by naming the round's own Run gates entry, `RG`, where the task run's names `G`.

**Depends on:** Task 2, which adds `USER_REVIEW_RUN_GATES_ENTRY` (`"RG"`) to `records/ledger.py`.

**Where this task stops.** The task run's park text stays byte for byte. Raising the round's park, with its round line and raiser, is Task 6's.

**Why.** `host/gates_templates/not_fixable_park.md` closes on *"Going on to Phase D with the gate failing is not a route: `G` ticks only on `pass`, and Phase D halts while any entry is `[ ]`."* A round's ledger has no `G`; its Run gates entry is `RG`. The two routes above that sentence are the writer's in answer mode, which the round's driver runs (Task 7), so they stand for a round as written.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/not_fixable_park.md`
- `devscene-flow-host/tests/test_gates_parks.py`, `tests/test_run_gates_agreement.py`

**Work:**

- [ ] `not_fixable_park.md`: the token `<run_gates_entry>` in place of the `G` in *"`G` ticks only on `pass`"*.
- [ ] `gates_parks.py` → `gates_park`: a keyword `entry: str = RUN_GATES_ENTRY`, substituted for `<run_gates_entry>` in the same one pass as the other tokens. The docstring says so.
- [ ] `test_run_gates_agreement.py` check 8: compare the core's two route lines and two sentences with the body `gates_park` renders for the task run's `not_fixable` park at `unfixable_push`, not with the raw template, so the `G` the core states is still held byte for byte. Update the header's check 8 wording to match.
- [ ] `test_gates_parks.py`: the task run's body is unchanged; with `entry` `RG` the body carries `` `RG` ticks only on `pass` `` and no `` `G` ticks ``.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gates_parks.py` passes, and so does `tests/test_run_gates_agreement.py`, run the same way.
- `plugin/instructions/plan_orchestration_instructions_core.md` is not edited.
