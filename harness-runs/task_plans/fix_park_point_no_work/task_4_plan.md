### Task 4 — Commit a landed park point without `--require-work` in the flow host

**Goal:** In every loop row the flow host drives, a unit whose implementer returns `park_point_landed` closes with its readiness entry ticked. The host does not call `UnitNotes.report_implemented` for it, so `commit_entry` runs the wrapper without `--require-work`, and the index-only commit lands with no `no_work`. The step-6 progress line gains `park point landed: <cause>`. The `--require-work` guarantee is otherwise untouched.

**Depends on:**

- **Task 1.** It added `"park_point_landed": {}` to `vocabulary.outcomes` and `"park_point_landed": { "to": "advance", "reset": "iteration" }` to `nodes.implement.outcomes`, in `cli/templates/scripts/flows/` `task_implementation`, `task_parity_review`, `task_architecture_review`, `task_branch_review`, `task_skeptic_review` and `task_run_gates`. The generator this task extends must reproduce exactly that.
- **Task 2.** It declared the outcome in `plugin/schemas/layer-implementer.return.json`: `outcome` `park_point_landed`, a required one-line string `cause` naming the commit on `HEAD` that carries the person's change, and optional `flags`. The executor validates returns against that schema.

**Background this task acts on.**

- The guarantee to keep comes from `feat_commit_push_tick` and the lessons-ledger rule *"A unit's tick never lands without its work"*. `UnitNotes.require_work` is true on a fresh instance, so a drive entered past `pick` still requires work. Only a unit every layer of which closed without `implemented` since `begin_unit` commits without it.
- `park_point_landed` joins `prohibited` and `already_passing` in that set **by not calling `report_implemented`**. Change no `UnitNotes` or `EntryLoopFunctions` logic.
- Per the task prompt's 2026-12-15 decision, the host does not try to tell a park point from an ordinary unit.

The task prompt's acceptance cases, which this task's tests carry:

- (a) A park point on `HEAD` closes ticked with no `no_work`.
- (b) An ordinary unit returning `implemented` with no work file still gets `no_work`.
- (c) A drive resumed past `pick` still requires work.
- A park point not on `HEAD` returns `blocker` and escalates as today. Its route is unchanged.

**Where this layer stops.** No graph JSON, no plugin file and no `docs/` file. Those are Tasks 1, 2–3 and 5. `commit-on-branch.sh` is unchanged: without `--require-work` it already lands the index alone, with its `mark <token> done — <set>` body line.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_prompts.py`
- `devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` (docstring only)
- `devscene-flow-host/tests/entry_loop_graph.py`
- `devscene-flow-host/tests/test_entry_loop_graph.py`
- `devscene-flow-host/tests/test_loop_prompts.py`
- `devscene-flow-host/tests/test_run_gates_agreement.py`
- `devscene-flow-host/README.md`

**Work:**

- [ ] `host/loop_prompts.py`:
  - Add the `Final` constants `PARK_POINT_LANDED_OUTCOME = "park_point_landed"` and `PARK_POINT_LANDED_PREFIX = "park point landed: "`, beside `ALREADY_PASSING_OUTCOME` / `ALREADY_PASSING_PREFIX`.
  - In `EntryLoopExecutor._note`, after the flags are added: on `PARK_POINT_LANDED_OUTCOME` with a string `cause`, add `PARK_POINT_LANDED_PREFIX + cause` to `UnitNotes` and return. It never enters or alters the one-clause memory that `dispositioned:` / `already passing:` share.
  - Keep `report_implemented` called for `IMPLEMENTED_OUTCOME` alone.
  - Extend the module docstring's two `layer-implementer` bullets to say both facts.
- [ ] `host/entry_loop.py`: docstring only. The `UnitNotes.require_work` rule bullet reads *"only a unit every layer of which closed `prohibited`, `already_passing` or `park_point_landed` in this drive commits without it"*. No code change.
- [ ] `tests/entry_loop_graph.py` → `entry_loop_document`:
  - Declare `PARK_POINT_LANDED_OUTCOME: {}` in `outcomes` right after `ALREADY_PASSING_OUTCOME`.
  - Route it in `implement` to `_into_advance()` right after `already_passing`, on every variant.
  - Import the constant from `host/loop_prompts.py`.
  - Extend the docstring's `implement` routing sentence.

  The existing shipped-graph equality cases in `test_entry_loop_graph.py` and `test_run_gates_agreement.py` then hold Task 1's files to it.
- [ ] Tests:
  - **`tests/test_entry_loop_graph.py`**, modelled on `test_prohibited_skips_review_and_still_commits`:
    - (a) A reviewed task row, implementer `[Completed("park_point_landed")]` with `documents={"implement": {"cause": "abc1234 chore: Lock the Python workspace"}}` and **no work file**. It walks to done with the entry `[x]`. The one commit call carries no `--require-work`. No reviewer is dispatched. The narration ends `; park point landed: abc1234 chore: Lock the Python workspace`.
    - The same on the default (non-closing) variant over a `**Finding 1**` row. Unlike `already_passing`, it does not escalate there.
    - (b) The contrasting case: the same plant returning `Completed("implemented")` with no work file. Its commit carries `--require-work`, the wrapper refuses, and the walk returns to `pick` on `no_work`.
  - **`tests/test_loop_prompts.py`:**
    - (c) A fresh `UnitNotes()` that never saw `begin_unit` still has `require_work` true after a `park_point_landed` dispatch.
    - After `begin_unit`, `park_point_landed` leaves it false, and a later `implemented` layer makes it true.
    - The `park point landed: <cause>` clause is added beside a `dispositioned:` clause and never replaces it.
  - **`tests/test_run_gates_agreement.py`:** a static case. Every flow of `LOOP_FLOWS` and the Run gates graph routes `nodes.implement.outcomes.get("park_point_landed")` to exactly `{"to": "advance", "reset": "iteration"}`, so it fails when the edge is missing or routed elsewhere.
  - Each case's expected values are literals written from the rules above. Each test file's header gains the rule its new cases enforce.
- [ ] `devscene-flow-host/README.md`: in the routing paragraph (*"`implement`'s `prohibited` goes to `advance`, …"*), add that `park_point_landed` goes to `advance` in every row. Extend *"unless this drive saw every layer of the unit close `prohibited` or `already_passing`"* with `park_point_landed`.

**Verification:**

- Each edited test file passes through `bash scripts/python-service.sh --package devscene-flow-host test tests/<file>.py`, for `test_entry_loop_graph.py`, `test_loop_prompts.py` and `test_run_gates_agreement.py`.
- `git diff -- devscene-flow-host/src/devscene_flow_host/host/entry_loop.py` changes docstring lines only. `UnitNotes` and `EntryLoopFunctions._commit` are byte-identical.
- Case (a) shows the acceptance criterion end to end in the graph walk: a park point on `HEAD` ticks with no `no_work`. Cases (b) and (c) show the guarantee held.

- **Deviations from plan:**
  - **Assumption:** case (b) (`test_an_implemented_unit_with_no_work_file_is_still_refused`) scripts a second implementer dispatch, `park_point_landed`, after the refused `implemented` one, so the walk observed returning to `pick` on `no_work` then ends instead of reaching the `redo` cap that `test_a_second_no_work_refusal_in_a_row_stops` already covers; reversible by scripting `implemented` twice and asserting the `no_work` stop.
