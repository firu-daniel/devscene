# Code Review: feat_run_gates_round_driver

## Context

**Branch:** `feat_run_gates_round_driver`
**Date:** 2026-12-09
**Reviewed:** the whole branch diff against `origin/dev`: 51 files, +3969 / −158. The segments were:

- the gate launcher's `--stop` form and the supervisor's `TERM` sweep (`cli/templates/scripts/launch-sandboxed-gates.sh`, Task 1);
- the `task_run_gates` graph and its `OUTER_LOOP_SCRIPTS` row (Task 2);
- the Phase G driver paragraph in the core, the fork's `G` bullet and `AUTONOMOUS_FLOW.md` (Task 3);
- `RUN_GATES_ENTRY`, and the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` mirror and off-reason (Tasks 4–5);
- the lane reader `records/gate_lane.py`, the G.0 port `host/gate_rounds.py` with `records/test_fix_plans.py` and `clarifications.pairs_naming`, the exempt boundary rule in `host/time_budget.py`, the round runner `host/gate_round.py`, the function table `host/run_gates.py`, the row runner `host/run_gates_run.py`, and the engine wiring in `host/engine_run.py` / `host/phases.py` (Tasks 6–14);
- the core-agreement checks (Task 11);
- the README, schema, `docs/config.md`, `package.json` and `docs/` records (Tasks 15–17).

28 run-artifact files excluded from the reviewed diff.

**Tests.** Every new `devscene-flow-host` module has its suite, and each new test file opens with *"The rule this file exists to enforce"*. The test-support module `tests/fake_launcher.py` opens with *"The rule this module exists to enforce"*. Whether the suites pass is the Run gates phase's to establish: this review ran no suite. No new test reads a tree of repository files, so no `treeGuards` entry is owed: `tests/test_run_gates_agreement.py` reads the core and the graph, `tests/test_gate_lane.py` reads `harness-run-lib.sh`, and each is a fixed file.

**What was checked against its source.**
- `records/gate_lane.py` was checked against `run-test-suite.sh` → `wait_for_verdict`, `run_alive`, `emit_verdict` and `harness-run-lib.sh` → `hr_test_run_lane_dir`, `hr_sanitize_branch`, `hr_heartbeat_age`, `HR_TEST_RUN_STALE_SECONDS`.
- `host/gate_rounds.py` was checked arm by arm against `### G.0 Resolve the round` and its **Pending an answer.** paragraph.
- `lsg_stop` was checked against the launch form's `setsid … bash "$script_dir/launch-sandboxed-gates.sh" --supervise "$target" "$label"` line it matches.
- On `fail`, the session's G.1 collects the same verdict without a re-run: the launch form clears a stale `.verdict` before a fresh run and reuses a finished one on the same commit (`run-test-suite.sh` → `verdict_reusable`).
- The bwrap `TERM` behaviour the launcher header describes was taken on reading and not executed, because this host is not a bubblewrap host.

**`plugin` layer — clean pass against `.claude/context/plugin.md`.** These checks covered `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md` and `plugin/docs/AUTONOMOUS_FLOW.md`:
- *Cores are literal-free* (mode-contract rule 4). The core's new `## Phase G — Run gates` driver paragraph and the edited C2.4 closing sentence name no slash command, no absolute machine path and no reader-naming escalation phrase. The basenames they name (`devscene-run-driver`, `launch-sandboxed-gates.sh`, `run-test-suite.sh`) are the same kind the core's existing C2.4 driver paragraph already names.
- *A fork binds values and adds only what its mode adds.* The fork's `G` bullet adds one sentence and points to the core's `## Phase G — Run gates` for the mechanism instead of restating it.
- *Never paraphrase a wire literal.* The core spells the launcher call as `launch-sandboxed-gates.sh <repo_root> <gate_key>_round_<gate_round>`. Its arguments match the fork's `<gate_launcher>` binding byte for byte. The G.1 step-1 and step-4 lines are cited, not respelled.
- *A citation names the file and a heading that exists.* Every new `→ ##` citation in the three files targets `## Phase G — Run gates`, which the core carries exactly once. The `AUTONOMOUS_FLOW.md` rows keep the citation style and the point-don't-restate shape of their neighbours.

No check failed, so no `plugin` finding was filed.

**`cli` layer — clean pass against `.claude/context/cli.md`.** These checks covered `cli/src/config/model.ts`, `cli/src/generators/outerLoopScripts.ts`, `cli/templates/scripts/launch-sandboxed-gates.sh`, `cli/templates/scripts/autonomous-watcher.sh` and `cli/templates/scripts/flows/task_run_gates.graph.json`:
- *One string, one producer.* `task_run_gates.graph.json` is declared once, as an `OUTER_LOOP_SCRIPTS` row. A grep over `cli/src` finds the name nowhere else. Its only other occurrence is the expectation row in `cli/test/outer-loop-scripts.test.mjs`.
- *A reviewer holds a change to its module's own header.* The rule that `outerLoopScripts.ts` states ("single declaration") is met by the change. Its enumeration "the flow walker's hand-off with its flow graph" already left out the run driver's graphs on `origin/dev`, so this branch did not introduce that gap and it is not filed. The launcher's header was updated in the same edit as its new `--stop` form: the `Used by` lines name `--stop` and its sole issuer. The `scriptDrivenPlanning` doc comment in `model.ts` now names Phase G's gate round, which is what the key gates.
- *`cli/templates/` is outside the compiler.* The new graph template and both shell templates are exercised through `cli/test/` suites: `outer-loop-scripts.test.mjs`, `launch-sandboxed-gates.test.mjs` and `watcher-planning-driver.test.mjs`. Type-checking is not relied on.
- *Mirrors stay byte-true.* The watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` adds `G` last. That matches `records/ledger.py` → `RUN_GATES_ENTRY = "G"` and the order its comment states.

No check failed, so no `cli` finding was filed.

**`devscene-flow-host` layer — clean pass against `.claude/context/devscene-flow-host.md`.** These checks follow `## What accompanies a new unit here`, one set member at a time:
- *A new flow graph — its `CORE_FOR_FLOW` row.* `tests/core_agreement.py` → `CORE_FOR_FLOW` gains `"task_run_gates": "plugin/instructions/plan_orchestration_instructions_core.md"`, and the module docstring now lists the Run gates graph.
- *A new flow graph — its `_FUNCTION_TABLES` entry.* `tests/core_agreement.py` → `_FUNCTION_TABLES` gains `"task_run_gates": RUN_GATES_FUNCTIONS`, imported from `host/run_gates.py`. Check 11's docstring names that table.
- *A new flow graph — its load in `tests/test_core_agreement.py`.* `_real_graphs` loads `task_run_gates.graph.json`. So do the two setup-row cases that build their own graph map. `test_a_row_with_no_graph_is_found` expects the new `tables.task[6]` violation.
- *A function node — check 11 `function-bound`.* The graph's four function nodes are `resolve` → `resolve_gate_round`, `gates` → `run_gate_round`, `flip` → `flip_run_gates` and `push` → `push_branch`. Each name is a key of `host/run_gates.py` → `RUN_GATES_FUNCTIONS`. Those four are also the graph's whole `vocabulary.functions`, so no declared name is unbound.
- *A function node — check 12 `function-failure-resumes`.* Each of the four nodes routes `error` to `<ask>`, an `interrupt` binding, and resumes at itself (`resolve`, `gates`, `flip`, `push` respectively).
- *A new engine row — its `PHASE_TABLES` row.* `host/phases.py` → `RUN_GATES_PHASE = Phase("task_run_gates", (RUN_GATES_ENTRY,), "[gates-drive] ")` is appended to `PHASE_TABLES["task"]`. The module's *"Deliberately not covered"* line was updated to say that `G` now has a row.
- *A new engine row — its `_ROW_RUNNERS` runner.* `host/engine_run.py` → `_ROW_RUNNERS` gains `RUN_GATES_PHASE.flow: _run_gates_row`, over `host/run_gates_run.py` → `run_gates_row`.
- *A new engine row — its own resolved check.* `host/engine_run.py` → `_resolved` routes `RUN_GATES_PHASE.flow` to `_run_gates_resolved`. That check needs `G` resolved, and it also needs no saved `Interrupt` at a `FunctionNode` that resumes at itself. A saved walk the store cannot read counts as no park. `tests/test_engine_run.py` covers it in `test_g_ticked_with_a_saved_park_at_push_runs_the_gates_row` and the three cases beside it.
- *A record reader — its `Final` name constants.* `records/gate_lane.py` defines `LANE_DIRECTORY`, `GATE_RUN_STALE_SECONDS`, `RUNNING_SUFFIX`, `VERDICT_SUFFIX`, `PASS_LINE` and `FAIL_PREFIX`. `records/test_fix_plans.py` defines `TEST_FIX_PLANS_DIRECTORY` and `PARK_ANSWER_CONSUMED_PREFIX`.
- *A record reader — a docstring naming the reader it reads as.* `records/gate_lane.py` names `run-test-suite.sh` → `wait_for_verdict`, `run_alive`, `emit_verdict`, and `harness-run-lib.sh` → `hr_test_run_lane_dir`, `hr_sanitize_branch`, `hr_heartbeat_age`. The indices have no bash reader. Their reader is the core's G.0 `grep -c` forms, so `records/test_fix_plans.py` names `### G.0 Resolve the round` steps 1-2, its **Pending an answer.** paragraph and each `grep` it ports.
- *A record reader — one `RecordError` case per unreadable shape, asserting the exact message.* `gate_lane.py` has two shapes: a verdict file holding no verdict line, asserted as `'<path>' holds no verdict line` by the parametrised case at `tests/test_gate_lane.py` line ~81; and an empty branch, asserted by `test_an_empty_branch_is_a_record_error`. `test_fix_plans.py` also has two: a missing index, `test_a_missing_index_raises` (`…: no such test fix plan index`), and non-UTF-8 bytes, `test_an_index_that_is_not_utf8_raises` (`…: not UTF-8 text`).

No check failed, so no `devscene-flow-host` finding was filed.

**`general` layer — clean pass against `.claude/context/conventions.md`.** These checks covered `docs/config.md`, `docs/development.md`, `docs/flow-graph-walker.md`, `docs/watcher.md`, `package.json` and `schemas/devscene.config.schema.json`:
- *A configuration key is one contract in four places* (`### The order files are created, so a half-built feature is still coherent` → item 1). Only `execution.scriptDrivenPlanning`'s description changed. The schema, the `model.ts` doc comment and the `docs/config.md` §5 row now all say *"and Phase G's gate round (the round's launch, wait and `G` tick)"*, and each lists the same phases in the same order. The key's type and default did not change, so `cli/src/config/check.ts` correctly has no change.
- *Every shipped graph is schema-validated* (`docs/development.md` → **Gate 3**, leg `3g`). `package.json` → `validate:graphscene-schema` gains `-d cli/templates/scripts/flows/task_run_gates.graph.json`. `docs/development.md`'s `3g` sentence lists the Run gates graph to match.
- *Documents of record — a decision states its reason.* Every bullet of `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` → **Decision 2026-12-09** carries its own **Reason:**.
- *Documents of record — the walk-throughs that have not been run are listed.* Its **Not yet run.** paragraph says no drive has walked the row. It names the three hand-run checks still owed and the stubbed suites that hold the behaviour meanwhile. The C2 section's new **Not yet run.** paragraph gives its evidence as a quoted log line and three commit subjects, and records no figure.
- *Documents of record — a deferral names what it defers to.* *"G.2–G.4 stay the engine session's until **Test fix plans on the driver**"* names the follow-on item that the task prompt's **Split from Phase G** decision (2026-12-09) and its out-of-scope list both define. This is a driver-port item named the way this document already names its other items (`### Item 7 — every gate every round, closed by a round node`). It is not a directory README or CLI message deferring content to `docs/development.md` §6's legend, so no roadmap number is owed.
- *Documents of record — a measured fact.* The round-duration figure is the maintainer's 2026-12-06 decision, quoted from the task prompt and dated as a decision in the text. It is not given as a measurement of this repository's tree, so the measured-fact form does not bind it. Its provenance is cleared under **Lessons** below.
- *A prose document under `docs/` states its reader.* No new document was added. Every change edits a document that already carries that statement.

No check failed, so no `general` finding was filed.

**Lessons.** `harness-runs/lessons.md` was checked against the three ledger categories this diff exhibits:
- *A test-only override for a real backoff, capped at the production value* (ledger line 133). `host/gate_round.py` → `gate_poll_seconds` reads `PD_GATE_POLL_SECS` and returns `min(float(int(raw, 10)), GATE_POLL_SECONDS)`. An unset, empty or non-decimal value gives `GATE_POLL_SECONDS`. The suites that drive the wait end to end all set the override to `"0"`: `tests/test_run_gates.py`, `tests/test_run_gates_run.py` and `tests/test_run_gates_drive.py`. `GATE_PENDING_SECONDS` sets how often a line is narrated, not a wait, and `records/gate_lane.py` → `GATE_RUN_STALE_SECONDS` is judged against an injected `now`. Neither makes a suite sleep. The 30 s value mirrors `harness-run-lib.sh` → `HR_TEST_RUN_STALE_SECONDS=30`.
- *Every automatic retry in an unattended path is bounded* (ledger line 63). `host/gate_round.py` → `run_gate_round` relaunches on the first `no_run` behind a `relaunched` flag. A second `no_run` raises `GateRoundError(NO_RUN_ERROR)`, which `host/run_gates.py` maps to `Failed("agent", …)`. The graph routes the `gates` node's `error` to the `<ask>` interrupt, resuming at `gates`. That gives one park that names the error, with resume as the way on, and no further retry.
- *A wall-clock figure in a document of record is never one a run measured in its own session* (ledger line 45). *"A round takes 10, then 20, then over 40 minutes in this repository"* in `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` comes from the task prompt's **A gate round is exempt from the boundary time check** decision (decided 2026-12-06). It is the maintainer's figure, carried with that decision's date, and was not measured inside a run.

No category failed, so no lessons finding was filed.

**Pass 0.** `review-sweep.sh` exited `0`: no hits, so no finding came from the grep sweep. The new-symbol caller check found every new public reader, function table and row runner wired to a caller outside its defining file. The constants and names with no outside caller are module-internal literals used inside their own module.

**Leads.** The planning-round lead on `function_origin`'s bare-word fallback (`task_plan_reviews/…/review_2.md`) was checked and closed. Loop and setup rows write `<flow> <node>`. The only bare-node-id writer is the planning row, and its graph has no `resolve`, `gates`, `flip` or `push` node, so no other row's pair can be read as this graph's. The architecture lead about the real-graph agreement case is met, because `tests/test_core_agreement.py` → `_real_graphs` loads `task_run_gates`.

**Assumptions.** No `**Assumption:**` line exists in `harness-runs/task_plans/feat_run_gates_round_driver/`.

**Pass 2.** `harness-runs/task_plan_point_reviews/feat_run_gates_round_driver_task_plan/` does not exist, so nothing was carried over.

**Parity.** `phases.parity` is `false`, so no parity check ran.

One Nice to Have is left.

---

## Phase 2 Readiness — Ordered Fix List

1. [ ] **Finding 1** — Drop the unread `scratch` field from `RunGatesRequest` and its three call sites _(layer: devscene-flow-host)_

---

## Must Fix

_None._

---

## Should Fix

_None._

---

## Nice to Have

### 1. `RunGatesRequest.scratch` is carried but never read, against its own "fields a function-only row needs" docstring
→ [finding_1.md](feat_run_gates_round_driver_code_review/finding_1.md)

---

## Out of scope / verified-OK (intentional divergences / call-outs)

`phases.parity` is `false`, so this section is empty.
