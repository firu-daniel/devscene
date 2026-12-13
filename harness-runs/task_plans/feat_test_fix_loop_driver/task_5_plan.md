### Task 5 — Add the round-cap park text to `host/gates_parks.py`

**Goal:** Render the park the driver raises when the gates fail at the round cap: which logs to read, the latest test fix plan, and what has to happen before an answer leads to a fresh gate run.

**Where this task stops.** It renders text. Deciding to park, finding the logs and the latest index, and writing the question file are Task 8's, which calls the function below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_parks.py`
- `devscene-flow-host/src/devscene_flow_host/host/gates_templates/round_cap_park.md` (new)
- `devscene-flow-host/tests/test_gates_parks.py`

**Work:**

- [ ] **The template.** `round_cap_park.md` follows `plugin/instructions/plan_orchestration_instructions_core.md` → `### G.1 Run the gates`, its bullet on a `fail` at `MAX_GATE_ROUNDS`. In order: `Origin: Phase G gates`; one sentence that round `<gate_round>`'s gates failed at the cap of `<cap>` gate runs, so the gates are not converging and no further test fix plan is written; a `Logs:` list, `<logs>`; `Latest test fix plan: <index_path>`; `<rerun_note>`; then `## Q1 — How should Phase G continue?` and one line saying to answer once one of the steps above is done, or at once when the run resumes in a new GitHub job.
- [ ] **The function.** Add `round_cap_park(*, gate_round: int, cap: int, logs: Sequence[str], index_path: str, commit_path: str) -> GatesPark`, titled by a new `ROUND_CAP_TITLE`, `Phase G round {gate_round}: the gates failed at the round cap of {cap}`. `<rerun_note>` is the existing `rerun_note.md` rendered with `gate_round` and `commit_path`, reused as it is: it already states the two steps, the unchanged tree's outcome and the new-job case. `<logs>` is one `` - `<path>` `` line per log, in the order given. No log is a `ValueError`, since the round that failed always has one. Render in one pass, as the module's other parks are.
- [ ] **The docstring.** Add the park to *"The rule:"*, and say that finding the logs and the latest index is the caller's.
- [ ] **`tests/test_gates_parks.py`.** Add: the whole body for round 5 with the logs of rounds 1, 3 and 5, asserted as one literal; the title; a `commit_path` holding a `<cap>`-like token is not rescanned; no logs is the `ValueError`. Extend the header rule.

**Verification:**

- `tests/test_gates_parks.py` passes.
- The body names `commit_path` exactly as given, and holds no `<…>` token.
- `git diff` leaves `rerun_note.md` and every other template unchanged.
