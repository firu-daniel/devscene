# Review plan meta-review — iteration 1

The format is sound. The index has its Context, the `## Phase 2 Readiness — Ordered Fix List` before `## Must Fix`, the three grade sections and the call-out section. Its one readiness entry, its one `### 1.` pointer and `finding_1.md` correspond 1:1, and the unsuffixed index name matches the folder name. `finding_1.md` is correct on reading: `scratch` is read nowhere in `host/run_gates_run.py`, and `Path` stays in use after the field is dropped, so the import survives. Its two test runs touch only files the fix edits, and Nice to Have is the right grade. The three items below are missed checks.

## Must Fix

1. **`devscene-flow-host`'s required accompanying sets are not checked member by member** — Structure. Offending file: the index, `harness-runs/code_reviews/feat_run_gates_round_driver_code_review.md`.
   This diff adds a new engine row (`RUN_GATES_PHASE`), a new flow graph with four function nodes (`cli/templates/scripts/flows/task_run_gates.graph.json`) and two new record readers (`records/gate_lane.py`, `records/test_fix_plans.py`). `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here` defines a required set for each of these:
   - **A new flow graph:** its `CORE_FOR_FLOW` row, its `_FUNCTION_TABLES` entry and its load in `tests/test_core_agreement.py`.
   - **A function node:** its function-table entry (check 11), and an `error` edge to an interrupt that resumes at itself (check 12).
   - **A new engine row:** its `PHASE_TABLES` row, its `_ROW_RUNNERS` runner and its own resolved check.
   - **A record reader:** `Final` name constants, a docstring naming the bash reader it reads as, and one `RecordError` case per unreadable shape that asserts the exact message.

   The index checks only one member: `_real_graphs` loads `task_run_gates`. Everything else is covered by one aggregate Pass 0 sentence ("every new public reader, function table and row runner wired to a caller"). The `cli` and `plugin` layers each got a check-by-check clean pass. The largest layer in the diff got none.
   **Class:** Wrong build
   **Failure:** If the fix loop takes this index as the branch's code review, the new row, graph and readers close review with no recorded check of `_ROW_RUNNERS`, the resolved check, the four nodes' `error` edges or the readers' `RecordError` cases. `grep` over the index finds none of those names.
   **Fix:** In the index's Context, add a "**`devscene-flow-host` layer — clean pass against `.claude/context/devscene-flow-host.md`.**" paragraph, in the same shape as the `cli` and `plugin` ones. Give each set member its own bullet, saying where it was found. Leads on reading:
   - `tests/core_agreement.py`: the `"task_run_gates"` core row and its `RUN_GATES_FUNCTIONS` table entry.
   - `tests/test_core_agreement.py`: its graph loads.
   - `host/phases.py` → `PHASE_TABLES` / `RUN_GATES_PHASE`.
   - `host/engine_run.py` → `_ROW_RUNNERS` and `_run_gates_resolved`.
   - Each function node's `error` edge in the graph.
   - `records/gate_lane.py` and `records/test_fix_plans.py`: their `Final` constants, their docstrings naming `wait_for_verdict` / `hr_test_run_lane_dir` and the core, and their `RecordError` cases in `tests/test_gate_lane.py` and `tests/test_test_fix_plans.py`.

   If any member is missing, file it as its own new `finding_<N>.md` with a readiness entry and an index pointer instead.

2. **The `general` layer has no clean pass or finding drawn from `.claude/context/conventions.md`** — Structure. Offending file: the index.
   The diff touches `general`-layer paths: `docs/config.md`, `docs/development.md`, `docs/flow-graph-walker.md`, `docs/watcher.md`, `package.json` and `schemas/devscene.config.schema.json`. The Context lists them only as a reviewed segment ("the README, schema, `docs/config.md`, `package.json` and `docs/` records"). It shows no check drawn from the `general` layer's own rules:
   - The configuration key's four-place contract (`### The order files are created…` → item 1). The `execution.scriptDrivenPlanning` description changed in the schema, `model.ts` and `docs/config.md` §5. They must agree, and `check.ts` needs no change because the key's shape did not change.
   - The `validate:graphscene-schema` listing of the new graph.
   - `## Documents of record`, for the new **Decision 2026-12-09** and **Not yet run.** entries in `docs/flow-graph-walker.md`.
   **Class:** Wrong build
   **Failure:** If the fix loop takes this index as the branch's code review, six `general`-layer files close review with no check from that layer's conventions document recorded against them. The index has no `general` clean-pass paragraph and no `general`-tagged finding.
   **Fix:** In the index's Context, add a "**`general` layer — clean pass against `.claude/context/conventions.md`.**" paragraph covering at least the three checks above. Any of them that fails becomes its own new `finding_<N>.md` with a readiness entry and an index pointer.

3. **No finding or clean-pass rationale covers the lessons-ledger categories the diff exhibits** — Structure. Offending file: the index.
   The index never mentions `harness-runs/lessons.md`. The diff exhibits these ledger categories:
   - **New timing constants:** `host/gate_round.py` → `GATE_POLL_SECONDS`, `GATE_PENDING_SECONDS`, and the `PD_GATE_POLL_SECS` override, and `records/gate_lane.py` → `GATE_RUN_STALE_SECONDS`. Lesson: *"read that backoff from a test-only environment override capped at the production value"*.
   - **A bounded automatic retry:** a `no run in flight` read relaunches once. Lesson: *"Every automatic retry in an unattended path is bounded"*.
   - **A wall-clock figure in a document of record:** `docs/flow-graph-walker.md` → `### Phase G — the Run gates row` says *"a round takes 10, then 20, then over 40 minutes in this repository"*. Lesson: *"A wall-clock figure in a document of record is never one a run measured inside its own session"*.
   **Class:** Wrong build
   **Failure:** If the fix loop takes this index as the branch's code review, the branch closes review with three ledger categories it exhibits neither graded nor cleared. The index has no line naming `lessons.md`, `GATE_POLL_SECONDS` or the round-duration figure.
   **Fix:** In the index's Context, add a "**Lessons.**" paragraph with one clean-pass line per category above. On reading:
   - `gate_poll_seconds` caps the override with `min(…, GATE_POLL_SECONDS)`.
   - The relaunch is bounded at one.
   - The duration figure comes from the maintainer's 2026-12-06 decision quoted in the task prompt, not from an in-run measurement.

   Confirm each of these yourself. Any that does not hold becomes its own new `finding_<N>.md` with a readiness entry and an index pointer.
