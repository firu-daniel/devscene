### Task 11 — Hold the Run gates row's G.2 templates, heartbeats, cap, paths and park origins to the core

**Goal:** Extend the Run gates agreement suite so every copy the driver keeps of G.2's and `## Setup`'s text stays byte-equal to `plugin/instructions/plan_orchestration_instructions_core.md`. A drift is caught by the test, never by a run.

**Depends on:**
- **Task 6**:
  - `host/gate_templates/write.md`, `revise.md` and `gate.md`;
  - `host/fix_plan_prompts.py` → `PARK_CLAUSE`, `" Park answer: <question_file> + <answer_file>."`.
- **Task 1**'s graph heartbeats: `[G · test-fix-plan · iter {iteration}] → test-fix-plan-writer` on `write`, `answer` and `revise`, and `[G · test-fix-plan · arch · iter {iteration}] → architecture-reviewer` on `gate`.
- **Task 5**: `host/gate_rounds.py` → `MAX_GATE_ROUNDS`.
- **Task 4**: `records/test_fix_plans.py` → `test_fix_findings_dir` and `test_fix_review_folder`, `(state_dir, branch, gate_key, j) -> str`.
- **Task 9**: `host/gate_parks.py` → `WRITER_ORIGIN` and `GATE_ORIGIN`.
- **Task 3**: the core's text as it now stands. Task 3 changed only the driver paragraph, so G.2's blocks are the ones the templates copied.

**Where this layer stops.** A source guard, the last resort `.claude/context/conventions.md` → `## The testing bar` permits: no behavioural test starts a session that reads the core. It reads fixed files only, the core and the package-data templates, so it is no tree-reading test and owes no `treeGuards` registration. A mismatch is fixed in the copy that drifted, never here (`harness-runs/lessons.md` → *"When a change makes agent definitions state one rule in two places, … ships the static check"*).

### Targets

- `devscene-flow-host/tests/test_run_gates_agreement.py`

**Work:**

- [ ] **Templates.** Read each with `importlib.resources`.
  - `write.md` equals the one fenced block under G.2 that opens `Write the test fix plan.`
  - `gate.md` equals the fenced block that opens `story_path: <test_fix_plan_path>`.
  - `revise.md` equals the backticked sentence after *"dispatch `test-fix-plan-writer` with "*.
  - `PARK_CLAUSE` is a suffix of both writer templates.
- [ ] **Heartbeats.** Each graph node's `heartbeat`, with `{iteration}` written `<iteration>`, plus `  (#<total_dispatches>)`, equals its fenced heartbeat block under G.2.
- [ ] **Cap and paths.**
  - `MAX_GATE_ROUNDS` equals the integer in `### G.5`'s `` `MAX_GATE_ROUNDS = <N>` ``.
  - The `## Setup` step 2 table's `<test_fix_findings_dir>` and `<test_fix_review_folder>` path cells, their placeholders substituted, equal the two Task 4 functions for the same values. Follow the suite's existing `<test_fix_plan_path>` case.
- [ ] **Park origins.** `WRITER_ORIGIN` and `GATE_ORIGIN` each occur in G.2's text as a backticked origin: `` `Phase G test-fix-plan-writer` `` and `` `Phase G architecture-reviewer gate` ``.
- [ ] **Header and negative cases.**
  - Update the module header: the rule's list gains these items, and *"The graph has no dispatch node, no `findingsFolder` and no counters"* is replaced by what is true now.
  - One planted negative case copies the core under `tmp_path` with the write block changed by one character, and asserts the template case fails on it. Through the suite's existing one-helper core read, this shows no case passes vacuously.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates_agreement.py` passes, its existing four literal cases unchanged.
