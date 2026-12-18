### Task 2 — Read the planning cap from the halt message alone

**Goal:** Check 7, `cap-matches-core`, holds the planning graph's cap to three phrases of `plugin/instructions/task_plan_writing_instructions_core.md`. Two of them sit in the argument for `MAX_TOTAL_DISPATCHES = 40` in `## Setup (once per session)` step 4, which Task 9 cuts. Hold the cap to the one phrase that stays, the `5-revision caps` of the halt message in `## Safety contract` step 2.

**Where this task stops.** It edits no file under `plugin/`. The check must pass on today's core and on the core Task 9 leaves. The graph's cap and the halt message do not change. `docs/flow-graph-walker.md` is Task 18's.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] `core_agreement.py`, code: remove the two `step4` rows from `_ANCHORS`, keeping the `halt` row; remove the `step4` source and its `setup` local from `_cap_violations`; remove the `_STEP4_PHRASE` constant, which nothing then uses. Keep `_SETUP_HEADING`: the paths-table checks read it.
- [ ] `core_agreement.py`, module docstring, check 7: say the cap equals every integer the core's halt message states, and that for `task_run_gates` the core's safety phrase, which states the planning loop's cap, is not read. Change no other check's text.
- [ ] `test_core_agreement.py`: in `test_a_cap_the_core_does_not_state_is_found_at_every_anchor`, expect only the violation naming `## Safety contract step 2 `<N>-revision caps``, and rename the test to say the halt message. Delete `test_a_removed_iteration_phrase_refuses_to_pass` and `test_a_removed_caps_at_phrase_refuses_to_pass`. Keep `test_a_removed_revision_caps_phrase_refuses_to_pass`, which proves the remaining phrase is still required.
- [ ] Run `git grep -n -e '_STEP4_PHRASE' -e 'three cap' -e 'step-4' -- devscene-flow-host` and fix any remaining mention in this package.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes with the plugin files unchanged.
- The grep above prints nothing.
- A graph cap of 6 is still reported, and a core with no `5-revision caps` phrase is still refused.
