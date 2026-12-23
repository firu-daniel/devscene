### Task 9 — End a docs drive at done so the end-of-run checks run

**Goal:** A docs drive whose documents row ends with every box ticked answers `next: done` after the configured end-of-run checks passed, and an interrupted fix neither reopens a committed box nor is lost at the next launch.

**Depends on:** Task 8, after which the documents row answers `handed_off` only when no checklist entry is open, and `unfinished` otherwise, the docs phase found off included.

**What already works.** `commands/run_driver.py` → `_drive` runs `run_end_of_run_step` for any engine whose drive hands off `NEXT_DONE`, after the drive's last commits. The step parks on a check that still fails, needs an answer before it runs again, commits what a fix changed, and keeps its record beside the walk until all is committed. The docs start has no working-tree check that could park on an interrupted fix.

**The one gap.** Before the start, a docs drive runs `reopen_uncommitted_ticks`, which opens a ticked box whose entry `HEAD` does not vouch for by its text or by its slug and path. A killed fix may have rewritten a box line of the checklist itself. That box would be opened, committed by the start, and its document written again.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/engine_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/end_of_run_record.py`
- `devscene-flow-host/src/devscene_flow_host/commands/run_driver.py` — docstring only.
- `devscene-flow-host/src/devscene_flow_host/host/phases.py` — docstring only.
- `devscene-flow-host/tests/test_engine_run.py`, `devscene-flow-host/tests/test_end_of_run_record.py`, `devscene-flow-host/tests/test_run_driver_command.py`

**Work:**

- [ ] `end_of_run_record.py`: add `unfinished_docs_end_of_run(repo_root, state_dir, branch) -> bool`, true while the checklist `HEAD` holds (`committed_text`, `checklist_entries`) has at least one entry and no open one, and the branch's record exists, an undecodable one included. No checklist at `HEAD` is `False`. The ledger is never read. A checklist that is not UTF-8 is its reader's `RecordError`.
- [ ] `engine_run.py`: on the `docs` engine, skip `reopen_uncommitted_ticks` when that function holds, since every box was committed before the first fix began. `_run_docs_table` hands off at `NEXT_DONE`. Remove `NEXT_CHECKLIST` and the dispatch counter's reset, whose only reader was the removed session, with the unused import. Setup, `discard_walk` and the order of the steps stay.
- [ ] Docstrings: `engine_run.py`'s docs steps and `EngineOutcome`; `run_driver.py`'s stdout contract (the docs engine answers `next: done`, never `checklist`), `unfinished`, and which engines the end-of-run step runs for; `phases.py`'s two notes that leave the `INDEX` and the end to an engine session; `end_of_run_record.py`'s rule.
- [ ] `test_engine_run.py` and `test_end_of_run_record.py`: a ticked checklist hands off at `done`; an open entry with the docs phase off is `unfinished`; the counter file is left as the row left it; with a record and a finished checklist at `HEAD`, a rewritten box line on disk keeps its tick and the start's commit carries it; with no record, or with an entry open at `HEAD`, the tick is opened as today. Drop `FileDispatchCounter` from `_refuse_the_docs_steps`.
- [ ] `test_run_driver_command.py`: a docs drive over a ticked checklist runs the configured check after the hand-off line and answers `next: done`; with no check configured it logs no `[checks-drive] ` line; over an open checklist with `phases.docs` off it answers `stopped: unfinished` and runs no check. It writes no ledger and no observations file in any of them. Correct the suite header.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_engine_run.py`, and the same command for `tests/test_end_of_run_record.py` and `tests/test_run_driver_command.py`, pass.
- `git grep -nE "NEXT_CHECKLIST|next: checklist" -- devscene-flow-host/src` prints nothing.
- `unfinished_end_of_run`, the user-review round's test, is unchanged, and so is every step of the `task` and `user_review` engines.
- Lint and typecheck of the package pass.
