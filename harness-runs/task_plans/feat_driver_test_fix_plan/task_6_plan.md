### Task 6 — Give `RunGatesFunctions` the `answer` arm, the round-cap seam and `commit_test_fix_plan`

**Goal:** Bind the Run gates graph's function nodes to Task 2's routes. `resolve` answers `answer` on G.0's pending-answer arm instead of handing off. `run_gate_round` answers `round_cap` on a `fail` at `MAX_GATE_ROUNDS` or later. A new function, `commit_test_fix_plan`, makes G.3's one commit and tells a plan with fixes, or one written under the clause, from a `fixable: 0` plan without it.

**Depends on:** Task 2, whose graph routes `resolve` → `answer` → `write`, `gates` → `round_cap` → `gates_end` and `failed` → `write`, and binds function node `commit_plan` → `commit_test_fix_plan`, with outcomes `committed`, `unfixable`, `landed_wrong` and `error`. Task 3, which provides `MAX_GATE_ROUNDS`, `GateRound`, `test_fix_plan_path` and `test_fix_review_folder`.

**Where this layer stops.** This task changes `host/run_gates.py` only. Composing the walk with an executor, writing parks and consuming answer pairs are **Task 7**'s. This task gives Task 7 one hook, `on_plan_committed`, and nothing else.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_gates.py`
- `devscene-flow-host/tests/test_run_gates.py`

**The contract this task produces** (consumed by Tasks 7, 9 and 10):

- Constants `ANSWER_OUTCOME = "answer"`, `ROUND_CAP_OUTCOME = "round_cap"`, `UNFIXABLE_OUTCOME = "unfixable"`, `COMMIT_TEST_FIX_PLAN = "commit_test_fix_plan"`, and `RUN_GATES_FUNCTIONS` gaining `COMMIT_TEST_FIX_PLAN: COMMITTED_OUTCOME`. `RUN_GATES_EXEMPT` stays `{RUN_GATE_ROUND}`, so both dispatches are budgeted normally.
- `ANSWER_LINE` becomes `G: round {j} is pending an answer; the driver writes its test fix plan in answer mode`. `FIX_LINE` is unchanged. A new `ROUND_CAP_LINE` = `G: round {j} failed at the round cap of {cap}; the engine session runs Phase G from here`, and `COMMITTED_PLAN_LINE` = `G: round {j}'s test fix plan committed: {sha} {subject}`, `{sha}` `not reported` when none was printed.
- `RunGatesFunctions(..., on_plan_committed: Callable[[], None] = lambda: None)`, called once after each `commit_test_fix_plan` call whose outcome is `committed` or `unfixable`.

**Work:**

- [ ] `_resolve`: arm `answer` → narrate `ANSWER_LINE` → `Completed(ANSWER_OUTCOME)`. Arm `fix` → `FIX_LINE` → `Completed(HAND_OFF_OUTCOME)`, as today. Arm `run` unchanged.
- [ ] `_run_round`: a `fail` result with `gate_round.number >= MAX_GATE_ROUNDS` → narrate `ROUND_CAP_LINE` → `Completed(ROUND_CAP_OUTCOME)`. A `fail` below it stays `FAILED_OUTCOME`. This is the round-cap seam the task prompt decides (2026-12-10): the engine session's G.1 raises the round-cap park until **Test fix loop on the driver**.
- [ ] `commit_test_fix_plan`. Resolve the round **once, before any effect**, and use that `j` throughout: after a non-answer plan with no entry is committed, the tree reads it complete and derives `j + 1`. A re-run after the commit already landed (a drive killed between the commit and the walk recording it) may therefore derive `j + 1` with no index there. When round `j − 1`'s index is tracked and unmodified, treat that as the landed commit of round `j − 1` and read its committed text, with no wrapper call. When `<test_fix_plan_path>` is not a file and that fallback does not apply, return `Failed("agent", "commit_test_fix_plan at '<node>': round <j> has no test fix plan at <path>")` before any effect. Otherwise run `host/commit_points.py` → `commit_review_file` with the main checkout's wrapper, `plan` the index and `extra` `test_fix_review_folder(…, j)`, passed unconditionally (`### G.3 Commit the test fix plan`). This is `--unit review_plan_file --plan … --extra …`, with subject `chore: add code review for <branch>`, and no flip. Map the result with `commit_outcome(landed_wrong_reason(result, flip=None))` as `_flip` does. A wrapper `nothing to commit` exit while the index is tracked and unmodified is the commit already landed, and reads as landed (safe to run again). On a landed commit, read the index's committed text: no readiness entry (`has_any_entry` false) and no `Park answer consumed:` line (`has_park_answer_consumed` false) → `Completed(UNFIXABLE_OUTCOME)`; otherwise `Completed(COMMITTED_OUTCOME)`. Narrate `COMMITTED_PLAN_LINE`, then call `on_plan_committed`. Errors map through `commit_failure` as today.
- [ ] Docstring: extend *"The rule:"* with the three changes. Remove "G.2–G.4" from the hand-off wording, keeping only the `fix` arm's hand-off. Name `### G.3 Commit the test fix plan` as the commit's source.
- [ ] `tests/test_run_gates.py`, extending the existing cases:
  - `resolve` on an `answer` tree answers `answer` and narrates the new line;
  - `run_gate_round` with a fake lane `fail` at round 5 answers `round_cap` and at round 4 `failed`;
  - `commit_test_fix_plan` with a stub wrapper (the suite's existing commit-wrapper fake) on three trees: a plan with a `[ ]` entry → `committed`; an untracked plan with no entry and no marker → `unfixable`; an answer-mode plan with `Park answer consumed:` and no entry → `committed`;
  - a missing index → `Failed("agent", …)` with the wrapper never called;
  - `on_plan_committed` called once per landed commit.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_gates.py` passes.
- `RUN_GATES_FUNCTIONS`' keys equal the `vocabulary.functions` of Task 2's graph. Task 9's check 11 asserts it against the shipped file.
