### Task 10 — Hold the gates graph's fix loop to the canonical loop and the core

**Goal:** Make a drift in the copied loop nodes, in the `already_passing` route or in the round-cap route fail a test that names it.

**Depends on:** Task 1, whose graph carries `pick`, `implement`, `advance`, `commit` and `fix_push`, where `fix_push` is the canonical `push` renamed and `pick`'s `done` goes to `resolve`; Task 4, whose `gate_fix_row(j)` is row `G.4`; and Task 7, whose `RUN_GATES_FUNCTIONS` binds the loop's three functions.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_core_agreement.py`
- `devscene-flow-host/tests/test_run_gates_agreement.py`

**Work:**

- [ ] **`core_agreement.py`, checks 10 and 16.** For `task_run_gates`, check 10 runs on every dispatch node but `gates_dispatch.IMPLEMENT_NODE`, whose prompt is `host/loop_templates/`'s. For that node alone, check 16's two clauses run instead: it dispatches `IMPLEMENTER_AGENT` and declares no `promptSource`, reported at the same paths with the same wording. A `task_run_gates` graph with no such dispatch node is reported at `nodes`. Update the docstring for both checks.
- [ ] **`core_agreement.py`, a new check 18 `gate-stops`**, for `task_run_gates` only: `gates`' `round_cap` outcome is a binding edge to a stop binding with the reason `round_cap`, reported at `nodes.gates.outcomes.round_cap`, or at `nodes.gates.outcomes` when it is missing. It fails when the outcome routes anywhere else (`harness-runs/lessons.md` → *Tests and tree guards*).
- [ ] **`test_core_agreement.py`.** Add a planted case per new clause, each asserting the exact violation: `implement` dispatching another agent, `implement` declaring a `promptSource`, `round_cap` routed to `gates_end`, and no `round_cap` edge. The real-graph case stays.
- [ ] **`test_run_gates_agreement.py`, the loop.** Add a case that the graph's five loop nodes equal `entry_loop_document(review=False, already_passing_closes=True)`'s, with `push` renamed `fix_push` in the keys, the targets and the resumes, and `done` going to `resolve`. Add a case that in each of the five loop flows' shipped graphs `implement`'s `already_passing` is bound to `<escalate>` with the reason `already_passing`, while here it goes to `advance`.
- [ ] **`test_run_gates_agreement.py`, row `G.4`.** Add a case holding `gate_fix_row(3)` to row `G.4` of `plugin/instructions/unit_loop_core.md` → `## Substitution table` and to the core's `## Setup` step 2 cells: the rendered index and detail file, the `Review prompt first line`, the `commit unit`, and the heartbeat label `Item <N>`. One planted copy of the table with one cell changed is reported. Extend the header's numbered list, and drop its stale *"The graph's row … joins in a later change"* bullet.

**Deviations from plan:**

- Plan asked for check 16's wording unchanged on `implement`'s agent clause. Its generic wording, "which is neither 'layer-implementer' nor 'layer-reviewer'", is false when `implement` dispatches `layer-reviewer`, which this clause must report. Implemented with check 16's other agent wording, "not the <role>'s '<agent>'": `not the fix loop's 'layer-implementer'`. The `promptSource` clause keeps its wording.
- **Assumption:** check 18 also reports a missing `gates` function node, at `nodes`, so the check never passes without looking; reversible, one clause and one case.

**Verification:**

- `tests/test_core_agreement.py` and `tests/test_run_gates_agreement.py` pass.
- Neither test file reads a tree of files, only fixed ones, so no tree guard is owed.
