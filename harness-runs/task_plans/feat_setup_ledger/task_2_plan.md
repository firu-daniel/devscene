### Task 2 — Add the `mark_screened` screen function that flips `P0` to `[x]`

**Goal:** The driver's ledger is written with `P0` `[ ]` before the screen runs (Task 1). `record_screened` keeps the mark of a `P0` line that already exists (`host/screen_record.py` → *"Deliberately not covered: The entry's own mark"*). So the screen needs one more effect: once `screen_plan` reports `clear`, flip the engine's screen entry to `[x]`. This task adds that effect as its own function with its own check, engine-parameterised through `SCREEN_ENTRIES` like the five screen functions already there.

**Where this layer stops.** This task adds the function and the write. It does not add the graph node or the commit after it. **Task 4** adds node `mark_screened` (function `mark_screened`, outcome `marked`) after `commit_rescreened`, and node `commit_marked`, which reuses the existing `commit_screened` function: a `ledger-flip --entry P0` commit without `--push`. `SETUP_FUNCTIONS` (`host/setup_functions.py`) spreads `SCREEN_FUNCTIONS`, so the new name reaches the setup table with no edit there.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/screen_record.py`
- `devscene-flow-host/src/devscene_flow_host/host/screen_functions.py`
- `devscene-flow-host/tests/test_screen_record.py`
- `devscene-flow-host/tests/test_screen_functions.py`

**Work:**

- [ ] `screen_record.py` — add `mark_screened_entry(repo_root: Path, state_dir: str, branch: str, engine: str) -> bool`, checked before it acts:
  - **No write.** An engine with no `SCREEN_ENTRIES` row returns `False` and reads nothing. An entry line already `[x]` returns `False` and leaves the file untouched.
  - **The flip.** An entry line `- [ ] <id>.` is rewritten to `- [x] <id>.` and returns `True`.
  - **No entry line.** With no entry line in the section, `- [x] <entry text>` is inserted as the section's first line, as `append_screened_line` inserts one, and it returns `True`.
  - **`RecordError`s.** An entry line `[-]` is a `RecordError`: §1.3 makes `P0` never `[-]`. So are a missing ledger, a ledger that is not UTF-8, and a missing section heading, each in `append_screened_line`'s existing messages. The entry line is found as `append_screened_line` finds it.
  - **The write and the docstring.** It writes through the module's existing `_replace`. Extend the module docstring's rule to the new function, and narrow *"Deliberately not covered: The entry's own mark"* to `append_screened_line`.
- [ ] `screen_functions.py`:
  - Add `MARK_SCREENED: Final = "mark_screened"` and `MARKED_OUTCOME: Final = "marked"`, and the `SCREEN_FUNCTIONS` row `MARK_SCREENED: MARKED_OUTCOME`.
  - `_mark_screened` calls `mark_screened_entry` through `asyncio.to_thread` and answers `Completed(MARKED_OUTCOME)` whichever it returns. It reads no `ScreenState`, so a drive resumed with a fresh state still marks.
  - A `RecordError` becomes `Failed("agent", …)` through the existing `run` handler.
  - Update the docstring: *"six"* becomes *"seven"*, and add the function's bullet.
- [ ] `test_screen_record.py` — one case per clause above, each on a ledger planted under `tmp_path` with a hand-written expected text: `[ ]` flips and returns `True`; `[x]` stays byte-identical and returns `False`; no `P0` line inserts `- [x] P0. Untrusted input screened (prompt-injection-reviewer SAFE)` first under `## Planning`; `[-]` raises with its exact message; the `docs` engine returns `False` on a missing ledger.
- [ ] `test_screen_functions.py` — `mark_screened` answers `marked` on a fresh `ScreenState` with `P0` flipped on disk, and `Failed("agent")` on a ledger lacking `## Planning`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_record.py` and `bash scripts/python-service.sh --package devscene-flow-host test tests/test_screen_functions.py` pass.
- `SCREEN_FUNCTIONS` now has seven rows, and `host/setup_functions.py` → `SETUP_FUNCTIONS` reaches `mark_screened` without being edited.

**Deviations from plan:**
- `devscene-flow-host/tests/test_setup_functions.py` edited outside the Targets list: `test_the_table_is_check_task_prompt_and_the_six_screen_functions` asserts `SETUP_FUNCTIONS` by equality and `_SCREEN_FUNCTIONS` lists the screen names, so the new row would fail it. Added `mark_screened: marked` to both, renamed the case to `…_seven_screen_functions` and changed the module docstring's "six" to "seven". `host/setup_functions.py` itself is unedited.
- `devscene-flow-host/README.md` edited outside the Targets list: `## The layers` and **Check 11** said "the six screen functions", now "seven"; the `host/screen_record.py` description adds "and marks that entry `[x]`".
- `append_screened_line`'s ledger read, heading search and entry-line search are moved into a private `_read_section`, which `mark_screened_entry` shares, so the entry line is found the same way. Messages are unchanged.
- The `[-]` `RecordError` message is worded `the ledger '<rel>' marks its screen entry '<id>' skipped`; the plan names no wording.
