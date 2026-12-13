### Task 24 — Teach the fake agent to save a clean review, and drive one row over it

**Goal:** The stubbed agent behaves as the reviewers now do, and one loop row driven with it shows a clean review committed, a resume after it, and a killed review run again.

**Depends on:** Task 2 (graph routes), Tasks 7–10 (schemas: `findings_file` or `index_path` on `PASS`), Tasks 19, 20, 22 and 23 (the host).

**Who uses the fake next.** Tasks 25–28 script it through the two additions below.

### Targets

- `devscene-flow-host/tests/fake_planning_agent.py`
- `devscene-flow-host/tests/test_loop_run.py`

**Work:**

- [ ] `fake_planning_agent.py`, a branch reviewer: when the prompt carries an `index_path: <path>` line, the reviewer writes no `review_<n>.md`. On `PASS`, unless the entry's `writes` names that path, it writes a clean index there: an H1, `## Context` with one line, then `## Phase 2 Readiness — Ordered Fix List` holding `No findings.`. On `PASS` and `FAIL` it sets `findings_file` or `index_path` to that path when the schema branch for the outcome declares the field and the script did not set it. Generalise `_declares_findings_file` to take the field name.
- [ ] `fake_planning_agent.py`, a flat review: an entry key `review_text` replaces the text written to `<findings_folder>review_<n>.md`, so a script can save a `PASS` file carrying `## Should Fix`. Without the key the text is as today. State both in the module docstring.
- [ ] `test_loop_run.py`, the architecture row: the passing case now expects the index commit `--unit review_plan_file --plan <index> --flip A2g`, its push, then the `A2f` flip and its push, with one session and the index on disk. The resumed case plants a clean index with `A2g` ticked and still runs no session.
- [ ] The case that removes an untracked index: the leftover holds an open finding; the reviewer is dispatched after the removal, returns `PASS`, and the committed index is the new clean one, with no implementer dispatched.
- [ ] The meta-reviewed rows in this file that script a meta `PASS` or plant a tracked index: adjust to Task 19's restored line and to the meta file the fake saves. Update the file's docstring.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_loop_run.py` passes.
- The fake still writes only the paths its script names, the findings file its prompt names, and the index its prompt names.
