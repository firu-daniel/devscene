### Task 25 — Require the test fix plan gate's saved file, and drive both plan gates over a pass

**Goal:** The Run gates row accepts the architecture gate's `PASS` only with its saved file, and drives show that a task plan or test fix plan review with no Must Fix passes with its file saved and committed.

**Depends on:** Task 7 — `architecture-reviewer` returns `findings_file` on every `PASS` and `FAIL`. Task 24 — the fake agent's `review_text` entry key sets the text of the `review_<n>.md` a flat review saves.

**What already holds.** The planning row's round gates refuse a verdict with no round file (`host/planning_executor.py`), so only the Run gates row needs code. `commit_test_fix_plan` already passes the review folder as `--extra`.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/gates_dispatch.py`
- `devscene-flow-host/tests/test_gates_dispatch.py`
- `devscene-flow-host/tests/test_run_gates_drive.py`
- `devscene-flow-host/tests/test_planning_run.py`

**Work:**

- [ ] `GatesExecutor._gate`: on `PASS` and `FAIL`, a blank or absent `detail` is `Failed("infra", "<outcome> carries no findings_file")`, and a path that is not a file is `Failed("agent", "architecture-reviewer <outcome> named <path> but wrote no file")`, `<path>` repo-relative when under `repo_root`. Only a `FAIL`'s path is recorded as `findings()`, so a pass never reaches `revise`. Update the docstring's mapping.
- [ ] `test_gates_dispatch.py`: the two failures for each outcome; a `PASS` with its file passes through and leaves `GatesMemory.findings()` `None`.
- [ ] `test_run_gates_drive.py`: two drives over one `fail` round — the gate passes with a file that says `No findings.`, and passes with a file carrying only `## Should Fix` and `## Nice to Have`. In each, the writer is dispatched once, `review_0.md` is in the commit that carries the plan's index, and the findings are fixed. The existing gate-`FAIL` case keeps its result.
- [ ] `test_planning_run.py`: one drive in which both plan gates pass, one with no finding and one with only Should Fix and Nice to Have. The writer runs once, the round is committed with `--flip P1`, and both round files are on disk with the text their gate wrote. The existing `FAIL` round case keeps its result.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gates_dispatch.py`, and the same with `tests/test_run_gates_drive.py` and `tests/test_planning_run.py`, pass.
- No case scripts a verdict file by hand where the fake agent saves it.
