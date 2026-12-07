# devscene-flow-host review — 1. A driver park archives an answered escalation whose unit has not committed, so the unit's re-run on the next drive never gets the ruling — iteration 0

Confirmation note: the edited suites (`tests/test_loop_prompts.py`, `tests/test_run_driver_command.py`, `tests/test_engine_run.py`), the tree guards (`tests/test_boundary.py`, `tests/test_layers.py`), lint and typecheck could not be run in this review — the tool layer refused the Bash call. Everything below, and the absence of any Must Fix, is from reading `host/engine_run.py`, `host/loop_answers.py`, `commands/run_driver.py`, `records/clarifications.py` → `read_answered_pairs`, the README and the three test diffs.

## Nice to Have
1. **Ragged line in the reflowed module docstring** — `devscene-flow-host/tests/test_run_driver_command.py` (module docstring) — "commits the\nfirst drive's\n`graph-hash` before the setup row"
   When the `held:` clause was added, the docstring was reflowed only down to "first drive's", which now sits alone on its own short line before "`graph-hash` before the setup row, …".
   **Fix:** Reflow the rest of the paragraph so that "first drive's `graph-hash` before the setup row, which commits `ledger` and then …" fills the lines to the 100-column width the rest of the docstring uses.
