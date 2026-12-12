### Task 9 — Hold the gates graph to the core: checks 7 and 14, heartbeats, routes, cap and Setup paths

**Goal:** Every literal the driver now duplicates from `plugin/instructions/plan_orchestration_instructions_core.md` → `## Phase G — Run gates` is checked against the core: the two heartbeats, the round cap, the gate's iteration cap, the two new `## Setup` paths, and the `fixable: 0` park's two routes. The shipped graph passes `core_agreement_violations` now that it has dispatch nodes and counters. One rule stated in two places ships with the check that holds them aligned (`harness-runs/lessons.md` → *Agent prose*).

**Depends on:**
- Task 1 — the headings `### G.2 Write and review the test fix plan`, `### G.2.1 Architecture gate over the test fix plan` and `### G.2.2 Revise the test fix plan`, one fenced block each; the inline heartbeats `[G · test-fix-plan · iter <iteration>] → test-fix-plan-writer  (#<total_dispatches>)` and `[G · test-fix-plan · arch · iter <iteration>] → architecture-reviewer  (#<total_dispatches>)`; `` If `>= 5` `` under `### G.2.1`; and **The `fixable: 0` park's routes.** with its two bullet lines.
- Task 2 — the graph: `write`, `revise` and `arch` with their `heartbeat` and `promptSource`, `counters.iteration.cap` 5, and function node `commit_plan` → `commit_test_fix_plan` with a `landed_wrong` edge.
- Task 3 — `MAX_GATE_ROUNDS`, `test_fix_findings_dir`, `test_fix_review_folder`.
- Task 5 — `gates_templates/not_fixable_park.md`, read through `gates_parks`' template reader.
- Task 6 — `COMMIT_TEST_FIX_PLAN` in `RUN_GATES_FUNCTIONS`.

**Where this layer stops.** Test support and the package README only: no `src` module changes here. A mismatch these checks find is fixed in the copy that drifted, never by loosening the check (`devscene-flow-host/tests/test_run_gates_agreement.py` header).

### Targets

- `devscene-flow-host/tests/core_agreement.py` — checks 7 and 14 for the gates graph.
- `devscene-flow-host/tests/test_core_agreement.py` — its expectations for the shipped graph and the new arms.
- `devscene-flow-host/tests/test_run_gates_agreement.py` — the literal checks.
- `devscene-flow-host/README.md` — **Check 11.**'s sentence on this graph.

**Work:**

- [ ] `core_agreement.py`, check 7 `cap-matches-core`: for flow `task_run_gates`, read the cap from every `` `>= <N>` `` under the `### ` heading the `arch` node's `promptSource` names, in the document it names, up to the next `### `, as `_meta_cap_violations` reads a meta node's. Do not read the core's `## Setup` step-4 and safety phrases, which describe the planning loop. An `arch` node with no parseable `promptSource` is a finding naming the node, and so is a heading that yields no value. Extend the module docstring's check 7 paragraph to say so.
- [ ] `core_agreement.py`, check 14 `function-park-resumes`: add `host/run_gates.py` → `COMMIT_TEST_FIX_PLAN` to the commit functions that owe a `LANDED_WRONG_OUTCOME` edge resuming at the node itself, and say so in the docstring.
- [ ] `test_core_agreement.py`: the shipped `task_run_gates` graph yields no violation, which exercises checks 10, 11, 12 and 14 over the new nodes. Add a planted graph with `arch`'s cap changed to 4, giving check 7's finding with its exact text, and a planted graph with `commit_plan`'s `landed_wrong` edge removed, giving check 14's finding at `nodes.commit_plan.outcomes`.
- [ ] `test_run_gates_agreement.py`, numbered after the four it holds, each read through its one core-reading helper:
  - (5) each of `write`'s, `revise`'s and `arch`'s `heartbeat` equals the core's inline heartbeat span, less `  (#<total_dispatches>)`, with `<iteration>` written `{iteration}`;
  - (6) `MAX_GATE_ROUNDS` equals the integer in the core's `` `MAX_GATE_ROUNDS = <N>` ``;
  - (7) the `## Setup` step 2 cells for `<test_fix_findings_dir>` and `<test_fix_review_folder>`, placeholders substituted, equal Task 3's two functions;
  - (8) the two route bullet lines under **The `fixable: 0` park's routes.** occur, each byte for byte, in `not_fixable_park.md`.

  Each check gets one planted mismatch case under `tmp_path`, so none can pass vacuously. Rewrite the header's *"The graph has no dispatch node, no `findingsFolder` and no counters"* sentence to the new truth: checks 7 and 10 now run on it, and check 6 still finds nothing because the dispatch nodes declare no `findingsFolder`.
- [ ] `devscene-flow-host/README.md` → **Check 11.**: replace *"That graph has no dispatch node, so checks 6, 7 and 10 compare nothing for it"*. The table now binds `commit_test_fix_plan` too. Checks 7 and 10 run on the graph's `write`, `revise` and `arch` nodes, check 7 reading the gate's cap under `### G.2.1`, and check 6 compares nothing because no node declares a `findingsFolder`.

**Deviations from plan:**
- **Assumption:** `### G.2.2 Revise the test fix plan` carries no inline heartbeat span, only "heartbeat as G.2's", so check (5) holds `revise`'s `heartbeat` to `### G.2`'s span (`_HEARTBEAT_HEADINGS`). This is reversible: if G.2.2 later states its own span, change that mapping's one entry.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_agreement.py` pass against the real core and the real graph. This is the first run that reads Task 1's headings through Task 2's `promptSource` values, the index's first `Top risks:` entry.
- `test_run_gates_agreement.py` reads only the fixed files it names: the core, the graph and one template. It is not a tree-reading test, so it owes no `treeGuards` entry (`plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 8's boundary).
