### Task 13 — Document the round's Run gates row in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` describe the user-review engine's Run gates row as the code landed it.

**Depends on:** Tasks 1 to 12. Check each statement against the code they landed, never against this file.

The facts to state:

- The row `REVIEW_RUN_GATES_PHASE` (`host/phases.py`) walks `user_review_run_gates`, after the UI-test plan row, owning `RG`, under `[roundgates-drive] `. Its runner is `host/review_gates_run.py` → `run_review_gates_row`, and its exits are `host/review_gates_exits.py`'s.
- It reuses the task run's `RunGatesFunctions`, `GatesPromptBuilder`, `GatesExecutor` and park texts, keyed by `review_gate_key(<n>)` and `RG`. It runs the gate rounds, writes, checks and commits the round's test fix plan, and hands off at `RG` on the `fix` arm and on `in-session`; after a pass it ticks `RG` and the drive hands off at the next open entry.
- Its parks open with `RUN_GATES_PARK_LINE` and are read by round (`records/round_parks.py`). While `RG` is open in `HEAD`, the round's test fix plan paths are left out of the setup row's working-tree check (`host/open_review_gates.py`), and an `RG` tick on disk alone is undone before the graph-change gate.
- The new agreement check and its number, from `tests/core_agreement.py`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] `## What it reads, answers and keeps`: a paragraph **A user-review round's Run gates.** after **A user-review round's UI-test plan update.**, stating the facts above, and the row in **The phase table.**
- [ ] The paragraph on checks after **Check 21 for the UI-test plan update.**: one for the new check, in the same form.
- [ ] `## The command line`: the new prefix wherever the row prefixes are listed.

**Verification:**

- Every symbol and path the new text names is found by `grep -rn` under `devscene-flow-host/src` or `devscene-flow-host/tests`.
- The README still says that a task run's Run gates row and its fix loop are unchanged.

**Deviations from plan:**

- The README had no sentence saying a task run's Run gates row and fix loop are unchanged; the new **A user-review round's Run gates.** paragraph now says it, so the second verification bullet holds.
- Beyond the three Work items, sentences the new row made false were corrected: the opening paragraph of `## What it is` and **The run driver.** (the user-review engine's rows, `row_ran`), **A user-review round's start.** (the hand-off, `check_tree`'s left-out paths, the discarded walks), **A user-review round's fixes.** (`reopen_uncommitted_tick` covers `RG`), **The phase table.** (resolution, the `next: RG` hand-off, the `user_review` hand-off), Checks 11 and 18 (they now cover `user_review_run_gates`, as `tests/core_agreement.py` states), and the `## The layers` table (the new modules and names).
- `## The command line` → `--log` had no `[uitests-drive] ` entry; it was added beside `[roundgates-drive] `.
- Check 22 is run by `tests/test_review_gates_agreement.py`, not `tests/test_core_agreement.py`; the paragraph names the file that runs it.
