### Task 2 — Tell the user's changes in a round's two files from the run's

**Goal:** The guard that keeps a typed task run's closing steps off the user's files also judges the statistics and the observations of a user-review round correctly, what an interrupted step of either route left included.

**Depends on:** Task 1: a round's notes are entries of the drive's section, which the observations' record holds before the file is written.

**What is there.**

- `host/closing_files.py` → `users_closing_changes` names the uncommitted closing files that are the user's. A file is the run's when `ClosingFilesRecord` holds its digest, or by its own rule. The statistics' rule looks at the saved walk of `STATISTICS_PHASE` alone, a task run's.
- The observations' rule is `not Observations.users_edit()`. That method knows the entries the record holds. The entries under a round's label, `# User-review fix round <n>`, are in no record, so an uncommitted block of the run's counts as the user's when no digest was noted: after a kill between the write and the note, and after a headless drive was killed before its commit.
- `host/round_closing_observations.py` → `round_closing_label` and `round_closing_entries` derive that block from `HEAD` alone, so the same block can be derived again.
- `Observations` drops an uncommitted round block when it next reads the file for a write, so the step then writes it anew.
- `Observations.finish` drops the round's held entries, then asks `users_edit()` for a target with `users_checkout`. After a refused commit `put_back` restores the file only when `HEAD` holds it. Otherwise the refused file stays on disk with the round's block, and `finish` would take that block for the user's and commit nothing.
- `host/terminal_closing.py` → `GuardedClosingFunctions` and `guarded_functions` ask before `commit_statistics`, `write_closing_observations` and `commit_observations`, the function names both engines' graphs share.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/closing_files.py`
- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/src/devscene_flow_host/host/terminal_closing.py`
- `devscene-flow-host/tests/test_closing_files.py`, `devscene-flow-host/tests/test_observations.py`, `devscene-flow-host/tests/test_terminal_closing.py`

**Work:**

- [ ] `closing_files.py`: the statistics' rule reads the saved walk of whichever of `STATISTICS_PHASE` and `REVIEW_STATISTICS_PHASE` is in `graphs`. The nodes `write` and `commit` are named alike in both.
- [ ] `observations.py`: `users_edit` takes the round's label and its derived entries, none by default. An uncommitted block under exactly that label counts as the run's while each of its entries equals one of those given. Any other line in the block, another round's uncommitted block, and a changed or missing committed line make the file the user's, as today. `finish` hands `users_edit` the label and entries of the held block this drive wrote into the file (`label` set, `in_file`, not `committed`), taken before it drops them. Label and entries are compared as the file holds them, rewritten and scrubbed like every entry. The rewrite in `finish` then drops the block, as today. Update the docstring's rules on `finish` and `users_edit`.
- [ ] `closing_files.py`: `users_closing_changes` takes `review_round: int | None = None` and, with one, passes that round's label and entries. They are derived only when the file changed and no digest matches. An error while deriving makes the file the user's, never the run's.
- [ ] `terminal_closing.py`: `guarded_functions` takes the round and hands it on. With none, a task run's behaviour is unchanged.
- [ ] Update the lists of what cannot be told apart: for a round, an entry the user adds under the round's label in the exact words the run would write; and an edit of the statistics while their writer is out, after it was interrupted, or after a headless run started it.

**Verification:**

- `test_closing_files.py`, for a round: the statistics with a walk saved at `write` and at `commit` of the round's graph and no digest; the block left by a kill before the note; the block a headless drive left; the same block with one word changed, with one entry added, and under an older round's label. Rules a round shares with a task run get no second case.
- `test_observations.py`: the new arguments of `users_edit` with a block beside entries the record holds.
- `test_observations.py`, for `finish`: a typed target, no file at `HEAD`, a held round block and a recorded entry, and a first `commit` that is refused. `finish` commits the recorded entry without the block, logs no `EDITED_LINE`, and a later `start` recovers nothing. The same case with a line of the user's added to the file: `finish` logs `EDITED_LINE`, commits nothing and leaves the file as it is.
- `test_terminal_closing.py`: one case that the round reaches the check. `runs_closing_changes` answers as before.
- Expected labels and entries are literals.

**Deviations from plan:**

- **Assumption:** `round_closing_entries` logs a condition it cannot derive and raises nothing. Such a line counts as an error while deriving, so the file is the user's even where its block lacks that condition's entry. Reversible: it is one test in `closing_files.py` → `_is_runs_observations`.
- **Assumption:** an entry whose `## ` line the round's block at `HEAD` already holds is never counted as the run's, because `add_closing` adds none there. Reversible: it is one test in `Observations._is_edited`.
