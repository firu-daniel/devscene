### Task 14 — Update the flow host README

**Goal:** `devscene-flow-host/README.md` describes a docs catalog run that the driver runs from start to end, end-of-run checks included, and no longer describes a hand-off at the checklist.

**Depends on:** Tasks 6 to 9, whose behaviour this describes. In short:

- `host/catalog_index.py` says which entry is the `INDEX`: the one whose path is `INDEX.md` under `docs.root`, or a bare `INDEX` line. The final entry must be it, or it stays open.
- The `INDEX` is taken once every other entry is ticked, through the same graph nodes and the same record, commit and put-back. Its prompts are the blocks under `` ## Final entry — `INDEX` `` in the docs loop.
- `phases.docs` found off with an entry open is `stopped: unfinished`.
- With no entry open the drive ends at `next: done`, and the end-of-run step runs before that answer. `NEXT_CHECKLIST` and the dispatch counter's reset are gone.
- While the end-of-run step owes a commit on a finished checklist (`host/end_of_run_record.py` → `unfinished_docs_end_of_run`), a launch opens no box again.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A docs catalog run's start.** and **A docs catalog run's documents.**: the driver does the whole run. Add the `INDEX` to *What it does*, the two new causes to *An entry that stays open*, and the exception to *A tick no commit holds*. Replace *The hand-off* with how the run ends. Correct the sentence that the drive runs no end-of-run check.
- [ ] The opening section's list of the driver's rows, and the module tables and lists that name `NEXT_CHECKLIST` or say "but the `INDEX`": bring them in line, and add `host/catalog_index.py` beside the other catalog modules.
- [ ] **The phase table.**, and the list of what the driver writes: the `docs` engine hands off at `done`; the dispatch counter's line loses the `docs` drive's reset; the end-of-run record's line names its second reader.
- [ ] `## The command line`: the `--engine` row, and the exit table's rows for `0` and `3`. The `docs` engine answers `next: done` once every box is ticked and every check passed, and `park` may be its end-of-run step's.

**Verification:**

- `git grep -nE "NEXT_CHECKLIST|next: checklist" -- devscene-flow-host` prints nothing.
- `git grep -nE "engine session" -- devscene-flow-host/README.md` shows no claim that one takes part in a docs catalog run on the driver.
- Every symbol and file the changed passages name exists in the package.

**Deviations from plan:**

- The **Records.** paragraph was corrected too: `read_config` now also reads `projectName` and `parity.referenceName` (`records/config.py`), and the paragraph listed its keys as complete.
