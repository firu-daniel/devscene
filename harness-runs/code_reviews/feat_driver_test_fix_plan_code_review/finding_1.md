### 1. The `fixable: 0` park tells the person to stop the run through a literal `<state_dir>/STOP`

**File:** `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py` (`gates_park`) — "{"index_path": index_path, "gate_round": str(gate_round)}"; template `devscene-flow-host/src/devscene_flow_host/host/gates_templates/not_fixable_park.md` — "a run is stopped through `<state_dir>/STOP` or the kill switch"

`gates_park` renders `not_fixable_park.md` with only `index_path` and `gate_round` substituted, and the module docstring states this on purpose: *"every other `<…>`, `<state_dir>` among them, stays literal"*. So the question file the run driver writes for the `fixable: 0` park tells the person who answers it that *"a run is stopped through `<state_dir>/STOP`"*. That is the one park in this branch that tells its reader how to stop the run, and it names a placeholder, not the repository's real path. The adopter's configured `stateDir` (`harness-runs` here, `devscene/` by default) never appears.

Every other park and halt text the host renders spells the real directory: `host/run_exits.py` and `host/loop_exits.py` format `"Halted by STOP file at {state_dir}/"`. The core's sentence keeps `<state_dir>` because the core is prose a session resolves through its `## Resolved values` table. A question file is read by a person, and nothing resolves the token for them. The planning round flagged this as a lead (`harness-runs/architecture_reviews/feat_driver_test_fix_plan/review_2.md` → `## Incidental findings (not gating)`, first bullet).

Graded Should Fix: the reader is told how to stop a run and gets a placeholder where the path should be. An operator who knows the harness will translate it, so the failure sentence cannot name a step that certainly goes wrong.

**Fix:** substitute `<state_dir>` when the park is rendered, and keep the template byte-equal to the core, so Finding 2's check and the existing route check still compare template text with core text.

1. In `gates_parks.py`, add a keyword-only `state_dir: str` parameter to `gates_park`, and pass it into the `not_fixable` render:

   ```python
   body = _render(
       gates_template(NOT_FIXABLE_TEMPLATE),
       {"index_path": index_path, "gate_round": str(gate_round), "state_dir": state_dir},
   )
   ```

   Change the docstring sentence *"every other `<…>`, `<state_dir>` among them, stays literal"* to say that `<state_dir>` is replaced by the configured `stateDir` and every other `<…>` stays literal. Leave `not_fixable_park.md` unchanged.
2. In `devscene-flow-host/src/devscene_flow_host/host/run_gates_run.py` → `_gates_park`, pass `state_dir=state_dir` to `gates_park`. That function already binds `state_dir = request.state_dir`.
3. In `devscene-flow-host/tests/test_gates_parks.py`, pass `state_dir="harness-runs"` on every `gates_park` call. In `test_the_not_fixable_park_offers_the_two_routes_and_names_the_index`, change the expected line to `"is stopped through `harness-runs/STOP` or the kill switch.\n"`. Update the module docstring's rule to say the `fixable: 0` park names the configured STOP path.

Run only `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gates_parks.py`, the one test file this fix edits. The full suite, which also drives `_gates_park` through `tests/test_run_gates_run.py` and `tests/test_run_gates_drive.py`, runs in the Run gates phase.
