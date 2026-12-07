### Task 10 — A review row's exits: flow-qualified parks and a review-aware escalation

**Goal:** `act_on_loop_exit` writes every park a loop row raises as `<flow> <node>` — the graph's `flow` then the node id — so a park in one loop graph is never read as standing in another; and it acts on a review row's stops before any index exists: a reviewer escalation names the review, a pause before the reviewer names the reviewer as the next step, and a clean pass narrates that there was nothing to walk.

**Depends on:**
- Task 6: `call_failures.origin_node(graph, raised_by)` reads `<flow> <node>` back as `<node>` for that graph; the readers in `loop_entry.py` (Task 9) and `loop_answers.py` (Task 8) use it.
- Task 7: `entry_loop.GENERATE_NODE`, `LoopRow.generator` (`agent`, `step`, `label`, `review_entry`, `tokens`) and `entry_loop.open_unit(row, *, repo_root, state_dir, branch)`.

**Story-wide constraints this task acts on.** The park's first line is `loop_templates/escalation_park.md`'s, whose `<unit>` `host/loop_answers.py` → `escalation_unit` reads back: for a reviewer escalation `<unit>` is exactly `generator.label` (e.g. `the architecture review`), because Task 7's `on_committed(generator.label)` and Task 8's `notes_for(generator.label)` key on that text. `harness-runs/lessons.md` → *"A park the run cannot honour on resume is not a park"*: every park stays raised by a node of the loop graph, now qualified.

**Where this task stops.** The templates under `host/loop_templates/` are unchanged. `run_engine`'s `held` read is unchanged: it goes through `UnitAnswers`. This task changes the text a park writes, so it also owns the one existing assertion on that text outside its own suite: `tests/test_engine_run.py` → `test_an_implementer_blocker_parks_the_loop_row`'s `Raised by:` expectation, updated in this task's commit so no commit leaves it failing. Nothing else in that file is this task's: the review-row cases and the header rule are Task 14's, which `**Depends on:**` this task and edits the file after it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/loop_exits.py`
- `devscene-flow-host/tests/test_loop_exits.py`
- `devscene-flow-host/tests/test_engine_run.py` → `test_an_implementer_blocker_parks_the_loop_row`'s `Raised by:` expectation only

**Work:**

- [ ] `_park`'s callers pass `raised_by` as `f"{graph.flow} {node}"`: the escalation park (`stop.node`), the refused park (`PICK_NODE`) and the function park (`function_failure_park`'s `raised_by`, which is the node id). The park title and body are unchanged.
- [ ] `_escalate`: the unit is read through `open_unit(…)`; for a generator row whose index is not a file it is `generator.label`, never a readiness read. `_done`: for a generator row whose index is not a file, narrate `LOOP_PASSED_LINE = "{row}: {label} passed with no findings; no index to walk"` instead of `LOOP_DONE_LINE`.
- [ ] A pause or a time stop whose `pending_nodes` is `(GENERATE_NODE,)` takes `LOOP_GENERATE_NEXT_STEP = "dispatch {agent} for {label}"` (with `; {detail}` for a time stop, as `LOOP_BUDGET_NEXT_STEP` adds it) in place of `LOOP_NEXT_STEP`. Update the module docstring rule for the three changes in its existing style.
- [ ] `tests/test_loop_exits.py`, in the suite's style, with a generator row built in the test over the shipped `cli/templates/scripts/flows/task_architecture_review.graph.json`: a `Stop` at `generate` reason `blocker` writes a question whose `Raised by:` line is `task_architecture_review generate (script-driven planning)` and whose first body line ends `on the architecture review.`, with the return's `blocker` quoted; a `Halt("pause")` pending `generate` writes the pause with the new next step; an `End` with no index narrates the passed line; and the existing row-`A` cases now expect `Raised by: task_implementation <node> (script-driven planning)`.
- [ ] `tests/test_engine_run.py` → `test_an_implementer_blocker_parks_the_loop_row`: the expectation `Raised by: implement (script-driven planning)` becomes `Raised by: task_implementation implement (script-driven planning)` — the case's one `lines[2]` assertion. `host/engine_run.py` is **not** changed to restore the bare node id. Leave the bare-node park `_plant_answered_implement_park` plants (its `Raised by: implement (script-driven planning)` line) as it is, because `origin_node` still reads it back (Task 6's first-word fallback). Change nothing else in the file.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_exits.py` passes.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes — this task's edited file, every existing case included.
- `escalation_unit(<the written question>, "A2") == "the architecture review"` holds in one of the new cases.

**Deviations from plan:**
- Plan expected the existing row-`A` cases in `tests/test_loop_exits.py` to read `Raised by: task_implementation <node> (script-driven planning)`. That suite runs on `entry_loop_graph(…)`, whose flow is `entry_loop` (`tests/entry_loop_graph.py` → `FLOW`), and the shipped `task_implementation.graph.json` has no `review` node, which two of those cases need. The cases now expect `Raised by: entry_loop <node> (script-driven planning)`: `<flow> <node>` of the graph actually used. The `task_implementation` expectation stands where that graph is used: `tests/test_engine_run.py` → `test_an_implementer_blocker_parks_the_loop_row`.
- **Assumption:** the time-stop variant of the generate next step is its own constant, `LOOP_GENERATE_BUDGET_NEXT_STEP = LOOP_GENERATE_NEXT_STEP + "; {detail}"`, built the same way as `LOOP_BUDGET_NEXT_STEP`. Reversible: it is a naming choice, and the rendered text is the one the plan states.
- **Assumption:** an undelivered halt pending `generate` keeps `LOOP_UNDELIVERED_NEXT_STEP`, because the plan names only the pause and the time stop. Reversible: it only changes the wording of one pause line.
