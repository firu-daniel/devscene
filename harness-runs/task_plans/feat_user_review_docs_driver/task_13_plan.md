### Task 13 — Leave an unfinished docs step's files out of the round's working tree check

**Goal:** A launch after a stopped docs step does not park on the document, the target list or the docs record that step left modified, and still parks on every other modified tracked file.

**Depends on:** Task 7, `host/open_docs_step.py` → `unfinished_docs_paths(repo_root, state_dir, branch) -> tuple[str, ...]`, non-empty only while `HEAD`'s ledger has `RG` resolved and `R5d` open, a folder ending in `/`; Task 11, whose `engine_run.py` and `tests/test_engine_run.py` this task edits next.

How the paths are used: `engine_run.py` → `_left_by_an_earlier_drive` asks each step of the round, in ledger order, and the first that names any path decides. The setup row's `check_tree` leaves out each path and everything under one (`host/setup_functions.py` → `_left_by_an_interrupted_drive`).

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/setup_functions.py` — docstring only.
- `devscene-flow-host/tests/test_engine_run.py`

**Work:**

- [ ] `_left_by_an_earlier_drive`: ask `unfinished_docs_paths` after `unfinished_gate_paths` and before `unfinished_statistics_paths`, returning its paths with no fix unfinished. While `R5d` is open the statistics step has not run, so its file is no longer left out then.
- [ ] Step 3 of the module docstring, and the *"Which paths an interrupted drive may have left"* bullet of `setup_functions.py`: name the new source at its place.
- [ ] `test_engine_run.py`, in the form of the neighbouring cases for the other steps: with `RG` resolved and `R5d` open in `HEAD`, the setup request gets the docs step's paths and the fix row is told no fix is unfinished; with `R5d` resolved it gets the statistics file; with an unfinished test fix it still gets the whole tree; an `R5d` ticked on disk alone is reopened first and gives the docs step's paths.

**Verification:**

- `tests/test_engine_run.py` passes.
- With `R5d` open, a modified file outside the docs step's paths is still named by `check_tree`: a case asserts it through the setup request's paths and a source file.
