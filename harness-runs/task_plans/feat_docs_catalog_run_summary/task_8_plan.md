### Task 8 — Show the section landing through whole drives

**Goal:** Prove, with stubbed agents and the shipped graph, that a docs catalog run the driver finishes commits its section once, and that a section that cannot land never stops the run.

**Depends on:** Task 6, whose row functions log `docs: the run summary section was not written: <cause>` and `docs: the run summary section was not committed: <cause>`. Task 7, whose graph routes `next`'s `done` through `write_summary` and `commit_summary` to `documents_end`.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py` — an opt-in fake `run-summary.sh` and the `run-summary` commit.
- `devscene-flow-host/tests/test_docs_catalog_summary_drive.py` (new) — the drives.
**Work:**

- [ ] `docs_catalog_drive_run.py`: `DocsCatalogRun(..., summary_script=True)` plants a fake `bin/run-summary.sh` in the main checkout, shaped as `tests/review_complete_drive_run.py`'s: it takes `write-docs feat_x` alone, appends a fixed section under `## Docs catalog run` after a title when there is no file, prints `written:` or `unchanged:` and the section, and records its calls. A marker makes it exit `2`; another ends the section with a line `UNFIXED`. The wrapper then also commits `--artifact run-summary`, as `chore: Add run summary for feat_x`, and can be told to refuse it or to end the driver before or after it lands.
- [ ] Without `summary_script` the main checkout has no such script, so the driver logs that the section was not written and goes on. That keeps every existing drive suite's commits as they are. Say so in the module docstring, and add the helpers' names there.
- [ ] `test_docs_catalog_summary_drive.py`: the last entry's drive ends with the document's commit, then the section's, and answers `next: done`; a launch on a finished checklist adds the section when the branch has none and nothing when it has one; earlier sections stay a byte-for-byte prefix; an entry left open, and the docs phase off, write no section and make no script call.
- [ ] In the same file, with a check configured: a script that fails, a commit refused twice, and a changed documents graph each still reach the check and answer `next: done`, with one log line for the failure, no question, no ledger file and no docs agent started.
**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_catalog_summary_drive.py` passes.
- With `summary_script` left out, the planted main checkout and the wrapper's answers are what they were, so no other suite over this module needs an edit.
- Each case that lands a section finds exactly one `## Docs catalog run` line in the committed file.

**Deviations from plan:**

- The second Verification bullet, that no other suite over `docs_catalog_drive_run.py` needs an edit, rests on reading and on one case, not on running those suites: without `summary_script` the wrapper's `$summary` is empty, so a `run-summary` call still falls to the unknown-artifact refusal, and no `run-summary.sh` is planted. `test_a_main_checkout_without_the_script_is_one_line_and_the_check_still_runs` drives that shape. Running the other suites is deferred to the Run gates phase.
- The `UNFIXED` marker and the kills at a `run-summary` commit are planted here but no case of this task drives them; Task 9's suites are their first users.
