# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's new `ValueError` breaks an existing test its test list leaves out** — refers to review finding #1. File: `harness-runs/code_reviews/fix_driver_gate_round_env_and_reuse_code_review/finding_1.md`, step 5 ("Tests").
   Step 2 makes `gates_park` raise `ValueError("a questions park without the clause needs the commit path")` for every writer `questions` park with `under_clause=False` and no `commit_path`. Step 5 updates `_writer_questions`, the no-clause case and the driver test, and says nothing of `devscene-flow-host/tests/test_gates_parks.py` → `test_writer_text_holding_the_end_marker_is_never_inlined`. That test calls `gates_park("questions", node="write", …, under_clause=False, …)` directly, without `_writer_questions`, and asserts the whole body by equality. It fails twice over: first on the `ValueError`, then, once a path is passed, on the body, which now carries the note.
   Checked by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe <scratch file>`, which applied only the new parameter and the `ValueError` to an in-memory copy of `gates_parks.py` and called each test of that file: 8 passed, and 2 raised the new `ValueError`, the no-clause case the finding already updates and this one. The change to the body was read, not executed.
   **Class:** Wrong build
   **Failure:** If the implementer applies finding 1's steps 2 and 5 as written, then `test_writer_text_holding_the_end_marker_is_never_inlined` fails with `ValueError: a questions park without the clause needs the commit path`.
   **Fix:** in `finding_1.md`, step 5, extend the `test_gates_parks.py` bullet: `test_writer_text_holding_the_end_marker_is_never_inlined` also passes `commit_path="/run/harness-runs/test_run_logs/feat_x/task_round_1.commit"`, and its expected body gains the rendered note between the "escalated at" line and `## Q1`. The index needs no change.

## Should Fix
1. **Finding 1 adds `gate_commit_path` without its docstring rule** — refers to review finding #1, `finding_1.md`, step 3.
   `records/gate_lane.py`'s module docstring states the rule for each path function, `gate_log_path` included, and `.claude/context/devscene-flow-host.md` → `## Shared code and constants` requires a module to state its rule there. Step 2 asks for the docstring update in `gates_parks.py`; step 3 asks for none.
   **Fix:** in `finding_1.md`, step 3, add one sentence telling the implementer to name `gate_commit_path` beside `gate_log_path` in that docstring.
