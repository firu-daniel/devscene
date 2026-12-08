### Task 14 — `run_engine` drives both review rows end to end

**Goal:** Prove, through `run_engine` with a table that carries the two review rows, the behaviour the story promises: after Phase A the parity row resolves with nothing run when its entries are `[-]`, or runs as the architecture row does when they are open; a clean pass ticks `*g` then `*f` with no file; a `FAIL` commits the index with the `*g` tick, fixes each finding in its own `review_item` commit, ticks `*f`; a resume with `*g` `[x]` and no index never re-dispatches the reviewer; a reviewer `blocker` parks; and the drive hands off at `Bg`.

**Depends on:**
- Tasks 1–13: the two shipped graphs under `cli/templates/scripts/flows/`; `loop_rows.PARITY_REVIEW_FLOW == "task_parity_review"`, `ARCHITECTURE_REVIEW_FLOW == "task_architecture_review"` and their rows in `LOOP_ROWS`, which give them `_run_loop_row` and `loop_resolved` in `run_engine` with no change to `host/engine_run.py`; `records/ledger.py` → `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`; parks raised by `<flow> <node>` (Task 10): `act_on_loop_exit` writes every loop-row park's `Raised by:` line as `Raised by: <graph.flow> <node> (script-driven planning)`, so an implementer blocker on row `A` writes `Raised by: task_implementation implement (script-driven planning)` — and Task 10, which edits this task's `tests/test_engine_run.py` first, already changed `test_an_implementer_blocker_parks_the_loop_row`'s expectation to that flow-qualified form, so the file is green on entry to this task — while a park planted with a bare node id is still read back through `origin_node`'s first-word fallback; the fake reviewer able to write an index and a finding file (Task 9, `tests/fake_claude.py`).

**Where this task stops.** It builds its table in the test — `Phase("task_parity_review", ("A1.5g", "A1.5f"), "[parity-drive] ")` and `Phase("task_architecture_review", ("A2g", "A2f"), "[arch-drive] ")` after the planning and implementation rows — and does **not** edit `host/phases.py`, which is Task 15's. `host/engine_run.py` changes only if a case exposes a fault; its docstring step 6 already covers every `LOOP_ROWS` flow.

### Targets

- `devscene-flow-host/tests/test_engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py` — only if a case below exposes a fault there

**Work:**

- [ ] A parity-off case: planning and `A` resolved, `A1.5g` / `A1.5f` `[-]`, `A2g` / `A2f` `[ ]`, the fake `architecture-reviewer` returning `PASS` with no file — narration `[run-drive] phase task_parity_review: resolved`, one reviewer session narrated `[A2 · arch-review · iter 0] → architecture-reviewer` under `[arch-drive] `, `A2g` then `A2f` ticked in two `chore: Flow progress <entry> for <branch>` commits, no `architecture_branch_reviews/` file, and a hand-off `next: Bg`.
- [ ] A `FAIL` case: the fake reviewer writes the index with one `1. [ ] **Finding 1** — … _(layer: <a configured layer>)_` entry and a `### 1. …` pointer, and `finding_1.md`; the index commit carries the `A2g` tick; one `layer-implementer` session commits `fix: Architecture review finding 1 — …`; `A2f` ticks; hand-off `next: Bg`.
- [ ] A resume case: `A2g` `[x]`, no index on disk, `A2f` `[ ]` — no session runs, `A2f` ticks, hand-off `next: Bg`; and a parity-on case: `A1.5g` / `A1.5f` `[ ]`, the fake `business-parity-reviewer` returns `PASS`, its prompt carries `diff_base: origin/<the fixture's defaultBranch>` and `index_path: <state_dir>/business_parity_branch_reviews/<branch>_parity_review.md`, both parity entries tick, then the architecture row runs.
- [ ] A blocker case: the fake `architecture-reviewer` returns `blocker` — `EngineOutcome.kind == "park"`, the question `Raised by: task_architecture_review generate (script-driven planning)`, its body naming `the architecture review`; then, the pair answered, the next drive's reviewer prompt ends with the `context_notes:` block naming it, and the pair's index is in `consumed` once the review's commit or flip lands.
- [ ] Every existing case passes unchanged — `test_an_implementer_blocker_parks_the_loop_row` included, whose expectation Task 10 already moved to the flow-qualified `Raised by: task_implementation implement (script-driven planning)` in its own commit; do not edit that case. Leave the bare-node park `_plant_answered_implement_park` plants as it is, because `origin_node` still reads it back. Update the file's header rule to name the review rows.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py` passes, the new cases included.
- Every expected literal — narration, subjects, paths — is written in the test from the rules, never taken from the code's output.

**Deviations from plan:**
- **Assumption:** the parity-off case's "no `architecture_branch_reviews/` file" is asserted as no index on disk and nothing under `state/architecture_branch_reviews` tracked (`git ls-files`), because `tests/fake_planning_agent.py` → `_answer` writes `<findings_folder>review_0.md` for any reviewer `PASS` whose prompt carries `findings_folder:` — a fake's artifact, never committed. Reversible: tighten to "no file at all" if the fake stops writing on `PASS`.
- `host/engine_run.py` is unchanged: no case exposed a fault.
