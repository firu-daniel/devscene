### Task 19 — Teach the predicate host to answer whether the ledger already holds a planning entry `[-]`

**Goal:** `HarnessPredicateHost` gains a third name pattern, `ledger_<p1|p2|p3>_skipped`. It is true when the branch's flow-progress ledger already marks that planning entry `[-]`, and false when the ledger marks it otherwise, carries no such entry, or does not exist. The planning graph uses it from Task 1 onward. A walk resumed on a ledger written before this branch, whose `P2` a run-mode `qa` skip seeded `[-]`, then skips the UI-test loop instead of reaching a `--flip P2` that `commit-on-branch.sh` refuses ("a skipped entry is never flipped").

This task ships **first**, ahead of the `cli` tasks: it is the contract Task 1's graph entry consumes, and a graph that names a predicate the host cannot answer refuses the walk (`## Context` → **Ordering**).

**Where this task stops.**
- No graph asks `ledger_p2_skipped` yet. Task 1 adds the predicate and the `ui_writer` skip entry to `cli/templates/scripts/flows/task_plan_writing.graph.json`. Task 17 re-copies it.
- The run-mode pattern `run_mode_skips_<id>`, `RUN_MODE_PREDICATE`, the `skipped` keyword and the `read_run_mode` import all stay. Task 13 removes them, and keeps this task's pattern.
- The README's **Predicates.** paragraph is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/predicates.py`
- `devscene-flow-host/tests/test_predicates.py`

**Work:**

- [ ] **`host/predicates.py`: the pattern.**
  - Add `LEDGER_SKIPPED_PREDICATE: Final = re.compile(rf"^ledger_({'|'.join(entry.lower() for entry in PLANNING_ENTRIES)})_skipped$")`, importing `PLANNING_ENTRIES` from `records/ledger.py`. Predicate names are lower-case (GraphScene's `flow-graph.schema.json` → `predicateName`, `^[a-z][a-z0-9_-]*$`), so the entry id is lower-cased in the name and upper-cased back to read it.
  - In `_resolve`, after the phase branch and before the run-mode branch, answer it:
    - read `state_dir` from `read_config(self._repo_root)`;
    - when `ledger_path(self._repo_root, state_dir, self._branch)` is not a file, answer `False`. No ledger means no entry was seeded, and a supervised walk has none;
    - otherwise read `read_planning_marks(...)` and answer whether the entry's mark equals `SKIPPED_VALUE`.
  - A `RecordError` from either reader propagates, as the module's rule already says.
  - Import `ledger_path`, `read_planning_marks`, `SKIPPED_VALUE` and `PLANNING_ENTRIES` from `devscene_flow_host.records.ledger`. Every one of them is kept by Task 15.
- [ ] **`host/predicates.py`: the docstring.** The rule names three patterns: `ledger_<entry>_skipped` from the ledger's planning marks, as `read_planning_marks` reads them, false when no ledger exists. Keep the rest of the rule, including "The records are re-read on every call".
- [ ] **`tests/test_predicates.py`.** Add a helper that plants a ledger carrying `- [<mark>] P2. UI-test plan converged …` under `state/flow_progress/feat_x_progress.md`, creating the directory with `exist_ok=True` and overwriting the file, so one case can plant twice. Then add:
  - with no ledger, `ledger_p2_skipped` is `False` and its `refusal_reason` is `None`;
  - with `- [-] P2.` it is `True`; with `- [ ] P2.` or `- [x] P2.` it is `False`;
  - on one host, plant `- [ ] P2.` and assert `False`, re-plant `- [-] P2.` and assert `True`. This pins that the ledger is re-read on every call;
  - `ledger_p4_skipped` is `None`, with the reason `"'ledger_p4_skipped' is not a predicate the harness answers"`, `_resolve`'s fallback string.
  - Restate the module docstring's rule to name the new pattern. Every expected value is a literal written from the rule above, never from a run's output.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_predicates.py` passes. This task edits that file.
- `git grep -n -F 'LEDGER_SKIPPED_PREDICATE' -- devscene-flow-host/src/devscene_flow_host/host/predicates.py` prints its declaration and its use in `_resolve`.
