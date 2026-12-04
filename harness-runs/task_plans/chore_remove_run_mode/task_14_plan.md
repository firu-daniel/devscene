### Task 14 — Remove the `📌 Run mode:` line from the run driver's hand-off

**Goal:**
- The run driver's planning hand-off (`host/run_exits.py` → `_handoff`) stops narrating a `📌 Run mode:` line and stops reading the ledger's `- skipped:` / `- ignored:` lines. The task prompt names this output's removal (`📌 Run mode:` disclosure line), so dropping it is the named divergence.
- The UI-test line's ledger fallback stops calling a `P2` `[-]` a run-mode skip.

**Depends on:**
- Task 1, whose graph no longer reports `ui_test` `run-mode-skipped`. Its `ui_writer` skip entry `ledger_p2_skipped` reports `ui_test` `seeded-skipped` when the ledger already holds `P2` `[-]` with `phases.qa` `true`, and routes to `commit_task_plan` without a P2 flip.
- Task 3, under which a `P2` `[-]` is seeded only when `phases.qa` is `false`. With `phases.qa` `true`, a `P2` `[-]` can only come from a ledger written before this branch. It stays resolved (`plugin/instructions/autonomous_pause_and_ledger.md` §1.5), and the hand-off reports it without naming a provenance it cannot read.

**Where this task stops.** `records/ledger.py` → `read_run_mode_entries`, `RunModeEntries` and `IgnoredEntry` lose their last caller here. Task 15 deletes them. The README's hand-off description is Task 16's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/run_exits.py`
- `devscene-flow-host/tests/test_run_exits.py`
- `devscene-flow-host/tests/test_run_driver_walk.py`

**Work:**

- [ ] **The hand-off.** In `run_exits.py`:
  - delete `_run_mode_line`, its call at the end of `_handoff`, and the `Final`s `RUN_MODE_NONE_LINE`, `RUN_MODE_SKIPPED_LINE`, `IGNORED_ITEM` and `IGNORED_REASON`;
  - delete the `read_run_mode_entries` and `ledger_path` imports if nothing else uses them, and `NONE_TEXT` only if nothing else uses it.
  
  The Done summary then ends on `DISPATCH_ADDITIONS_LINE`.
- [ ] **The UI-test fallback.**
  - Replace `UI_RUN_MODE_SKIPPED` / `UI_RUN_MODE_LINE` with `UI_SEEDED_SKIPPED: Final = "seeded-skipped"` and `UI_SEEDED_SKIPPED_LINE: Final = "ui_test: skipped — P2 was seeded [-] when the ledger was created"`.
  - `_ui_status` returns `UI_SEEDED_SKIPPED` for a `P2` `[-]` with `phases.qa` `true`, and `UI_QA_OFF` with it `false`, as now. `_ui_line` maps the new status to the new line.
  - An `End` carrying a `ui_test` report is reported from that report, as now. `UI_SEEDED_SKIPPED`'s value `seeded-skipped` is the report Task 1's graph emits for a seeded `P2`. So a walk that skipped the UI-test loop that way, and the ledger fallback for a walk that never reached it, narrate the same line.
- [ ] **The docstring.**
  - Drop "(with `pd_run_mode_line`)" from the rule, and add the two departures from the retired bash driver as rule sentences, in the style of the existing "This is the one departure from `pd_ask_park`" sentence:
    - the Done summary carries no `📌 Run mode:` line, because the task prompt removes it;
    - a `P2` `[-]` with `qa` on reads as seeded at ledger creation, not as a run-mode skip.
  - Restate "This is the one departure" so it no longer claims to be the only one.
- [ ] **The tests.**
  - `test_run_exits.py`:
    - delete `test_the_run_mode_line_lists_the_skipped_ids_and_each_ignored_entry` and `test_a_skipped_value_of_none_is_run_mode_none_with_its_ignored_entries`;
    - rename `test_the_ui_test_fallback_with_p2_skipped_and_qa_on_is_run_mode_skipped` to `…_is_seeded_skipped`, asserting `narrated[4] == "ui_test: skipped — P2 was seeded [-] when the ledger was created"`;
    - add one case where `run.act(_end((("ui_test", "seeded-skipped"),)))` narrates that same line at `narrated[4]`;
    - drop the closing `"📌 Run mode: none"` from every full narration list;
    - simplify `_LEDGER` and `_Run`'s `run_mode` parameter to the current block shape (`- phases: …` and `- remote-skipped: none`);
    - add one case where a ledger still carrying `- skipped: qa` and `- ignored: …` lines narrates no line starting `📌 Run mode`;
    - restate the module docstring's "its `📌 Run mode:` line as `pd_run_mode_line` formatted it".
  - `test_run_driver_walk.py`: drop `"[plan-drive] 📌 Run mode: none"` from the expected log.
  - **Deviations from plan:** The plan's docstring sentence and new test both name the literal `📌 Run mode`, which its own `git grep` verification requires to appear nowhere outside `test_ledger.py`. Implemented the `run_exits.py` docstring sentence as "carries no run-mode line", the test module docstring as "the summary ending on its dispatch-additions line however the ledger's `## Run mode` block reads", and the new case's check as no narrated line starting `📌 Run` (which `📌 Dispatch additions: none` does not match), so the grep prints only `test_ledger.py` lines.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_exits.py` passes. This task edits that file.
- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py` passes. This task edits that file.
- `git grep -n -e '📌 Run mode' -e RUN_MODE_NONE -e RUN_MODE_SKIPPED -e UI_RUN_MODE -e run-mode-skipped -e read_run_mode_entries -- devscene-flow-host/src/devscene_flow_host/host devscene-flow-host/tests` prints nothing outside `devscene-flow-host/tests/test_ledger.py`, which Task 15 rewrites.
