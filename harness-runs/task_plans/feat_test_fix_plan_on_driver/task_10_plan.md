### Task 10 — Core agreement holds the grown Run gates graph: its gate cap to G.2, its prompts exempt from check 10, its commit's park

**Goal:** Make `tests/core_agreement.py` judge the extended `task_run_gates` graph correctly:
- check 7 reads the gate loop's cap from G.2;
- check 10 skips its dispatch nodes, whose prompts are `host/gate_templates/`'s;
- check 11 binds its two new functions;
- check 14 owes `commit_fix_plan` a `landed_wrong` park resuming at itself.

**Depends on:**
- **Task 1**'s graph: `counters.iteration.cap` `5`; dispatch nodes `write`, `answer`, `revise` and `gate` with no `promptSource`; function node `commit_plan` running `commit_fix_plan` with a `landed_wrong` edge to `<ask>` resuming at `commit_plan`.
- **Task 8**: `host/run_gates.py` → `RUN_GATES_FUNCTIONS` binds `resolve_gate_round`, `run_gate_round`, `commit_fix_plan`, `route_fix_plan`, `flip_run_gates` and `push_branch`, and exports `COMMIT_FIX_PLAN`.

**Where this layer stops.** The checks only, which are the harness's dev-time test support, never shipped. Task 11 holds the row's literals and templates to the core. A check guarding a "must route to X" rule fails when the outcome routes anywhere else or is missing (`harness-runs/lessons.md` → *"A static check guarding a 'must route to X' rule…"*), so check 14's new clause reports a missing edge as well as a misrouted one, as it already does for its other commit functions.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`

**Work:**

- [ ] **Check 7 (`_cap_violations`).** For `graph.flow == "task_run_gates"`, the cap is held to every `` `>= <N>` `` under the flow core's `### G.2 Write and review the test fix plan`, up to the next `### `, read as `_meta_cap_violations` reads a heading. No value is a finding naming that heading, never an empty pass. The planning core's step-4 and halt anchors are not read for this flow.
- [ ] **Check 10 (`_prompt_source_violations`).** Not run for `task_run_gates`. Its dispatch nodes take their prompts from `host/gate_templates/`, which Task 11 holds to G.2, as `LOOP_FLOWS`' prompts are `host/loop_templates/`'s. Name the exemption in the module docstring's check-10 bullet.
- [ ] **Check 14 (`function-park-resumes`).** `host/run_gates.py` → `COMMIT_FIX_PLAN` joins the commit functions owing a `LANDED_WRONG_OUTCOME` edge bound to an interrupt resuming at the node itself, reported as the clause reports the others.
- [ ] **Docstring.** Update the module docstring's checks 7, 10, 11 and 14 to say this, and drop *"The graph has no dispatch node"* wherever this module states it.
- [ ] **`tests/test_core_agreement.py`.**
  - The shipped `task_run_gates` graph yields no violation.
  - Planted copies under `tmp_path`, one change each, each assert the exact violation text:
    - `counters.iteration.cap` set to `4` gives check 7's `graph cap 4, … states 5 at ### G.2 …` finding;
    - `commit_plan`'s `landed_wrong` edge removed gives check 14's finding at `nodes.commit_plan.outcomes`;
    - `commit_plan`'s `landed_wrong` edge routed `"to": "route"` gives its finding at `nodes.commit_plan.outcomes.landed_wrong`.
  - A planted dispatch node with no `promptSource` gives no check-10 finding for this flow.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` passes, every other flow's expectations unchanged.

**Deviations from plan:**

- *"The graph has no dispatch node"* does not occur in `tests/core_agreement.py`, so nothing was dropped there; it occurs only in `tests/test_run_gates_agreement.py`'s header, which is Task 11's target (`task_11_plan.md` → *"is replaced by what is true now"*), and was left to it.
- **Assumption:** added `test_a_removed_g2_cap_phrase_refuses_to_pass`, a planted core with G.2's `>= 5` removed asserting the refusal naming `### G.2 Write and review the test fix plan`, because the layer conventions ask one case per clause and the Work bullet makes "no value" a clause; reversible by deleting the case.
- **Assumption:** the flow name is a new `RUN_GATES_FLOW` constant in `tests/core_agreement.py`, replacing the `"task_run_gates"` literals in `CORE_FOR_FLOW` and `_FUNCTION_TABLES`; reversible.
